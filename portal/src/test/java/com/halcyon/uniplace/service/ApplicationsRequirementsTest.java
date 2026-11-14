package com.halcyon.uniplace.service;

import com.halcyon.uniplace.domain.*;
import com.halcyon.uniplace.engine.EngineClient;
import com.halcyon.uniplace.engine.EngineDtos.*;
import com.halcyon.uniplace.engine.EngineRequestMapper;
import com.halcyon.uniplace.engine.MatchScoreService;
import com.halcyon.uniplace.support.IntegrationTest;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.mock.mockito.MockBean;
import java.math.BigDecimal;
import java.util.List;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;

/** Requirement oracles, deliberately independent of the vendor's assertions. See docs/test-cases.md. */
class ApplicationsRequirementsTest extends IntegrationTest {
    @Autowired ApplicationService service;
    @Autowired RankingService ranking;
    @Autowired EngineRequestMapper mapper;
    @Autowired MatchScoreService matchScores;
    @MockBean EngineClient engine;
    Company company;
    Posting posting;
    Student student;
    User owner;
    User recruiter;

    @BeforeEach void fixtures() {
        company = company("Applications QA", CompanyStatus.APPROVED);
        posting = openPosting(company, "Applications QA Intern", List.of("Java"), 2);
        student = student("3.20", List.of("Java"));
        owner = studentUser(student);
        recruiter = recruiter(company);
        validDocuments(student);
        when(engine.checkEligibility(any())).thenReturn(EligibilityResult.ok());
        when(engine.match(any())).thenReturn(new MatchResult(70, List.of("Java"), List.of(), List.of()));
    }

    @ParameterizedTest @ValueSource(ints = {100, 2000})
    void TC_APP_001_APP_01_acceptsInclusiveLetterBoundaries(int length) {
        Application result = service.submit(owner, posting.getId(), "x".repeat(length));
        assertEquals(ApplicationState.SUBMITTED, result.getState());
        assertEquals(length, result.getLetter().length());
        assertEquals(70, result.getMatchScore());
    }

    @ParameterizedTest @ValueSource(ints = {99, 2001})
    void TC_APP_002_APP_01_refusesOutsideLetterBoundaries(int length) {
        assertThrows(BusinessRuleException.class, () -> service.submit(owner, posting.getId(), "x".repeat(length)));
        assertEquals(0, applications.count());
    }

    @Test void TC_APP_003_APP_02_probationUsesLimitTwo() {
        Student probation = student("1.80", List.of("Java"));
        assertEquals(Standing.PROBATION, probation.getStanding());
        assertEquals(2, service.activeLimitFor(probation));
    }

    @Test void TC_APP_004_APP_02_withdrawnDoesNotConsumeAnActiveSlot() {
        application(student, posting, ApplicationState.WITHDRAWN, 70);
        application(student, posting, ApplicationState.SUBMITTED, 70);
        assertEquals(1, service.countActive(student));
    }

    @Test void TC_APP_005_APP_03_canReapplyAfterRejection() {
        application(student, posting, ApplicationState.REJECTED, 70);
        Application result = assertDoesNotThrow(() -> service.submit(owner, posting.getId(), "x".repeat(100)));
        assertEquals(ApplicationState.SUBMITTED, result.getState());
        assertEquals(2, applications.count());
    }

    @Test void TC_APP_006_APP_03_canReapplyAfterWithdrawal() {
        application(student, posting, ApplicationState.WITHDRAWN, 70);
        Application result = service.submit(owner, posting.getId(), "x".repeat(100));
        assertEquals(ApplicationState.SUBMITTED, result.getState());
        assertEquals(2, applications.count());
    }

    @Test void TC_APP_007_APP_05_sequentialRetryCreatesOneRecord() {
        service.submit(owner, posting.getId(), "x".repeat(100));
        assertThrows(BusinessRuleException.class, () -> service.submit(owner, posting.getId(), "x".repeat(100)));
        assertEquals(1, applications.count());
    }

    @Test void TC_APP_008_APP_07_thresholdEqualityNeedsNoOverride() {
        Application a = application(student, posting, ApplicationState.SUBMITTED, 60);
        assertDoesNotThrow(() -> service.shortlist(recruiter, a.getId(), null));
        assertEquals(ApplicationState.SHORTLISTED, applications.findById(a.getId()).orElseThrow().getState());
    }

    @Test void TC_APP_009_APP_06_APP_08_acceptedCannotBeWithdrawn() {
        Application a = application(student, posting, ApplicationState.ACCEPTED, 70);
        assertThrows(BusinessRuleException.class, () -> service.withdraw(owner, a.getId()));
        assertEquals(ApplicationState.ACCEPTED, applications.findById(a.getId()).orElseThrow().getState());
    }

    @Test void TC_APP_010_USR_05_otherStudentCannotWithdraw() {
        Application a = application(student, posting, ApplicationState.SUBMITTED, 70);
        User stranger = studentUser(student("3.00", List.of("Java")));
        assertThrows(ForbiddenException.class, () -> service.withdraw(stranger, a.getId()));
        assertEquals(ApplicationState.SUBMITTED, applications.findById(a.getId()).orElseThrow().getState());
    }

    @Test void TC_APP_011_COM_02_suspendedCompanyFreezesTransitions() {
        Application a = application(student, posting, ApplicationState.SUBMITTED, 90);
        company.setStatus(CompanyStatus.SUSPENDED);
        companies.save(company);
        assertThrows(BusinessRuleException.class, () -> service.shortlist(recruiter, a.getId(), null));
        assertEquals(ApplicationState.SUBMITTED, applications.findById(a.getId()).orElseThrow().getState());
    }

    @Test void TC_APP_012_APP_04_eligibilityUsesPostingGpa() {
        posting.setMinGpa(new BigDecimal("3.50"));
        EligibilityRequest request = mapper.toEligibilityRequest(student, posting, List.of(), today());
        assertEquals(0, new BigDecimal("3.50").compareTo(request.minGpa));
    }

    @Test void TC_APP_013_APP_04_eligibilityIncludesPriorInternships() {
        student.setPriorInternships(2);
        student.setStanding(Standing.PROBATION);
        EligibilityRequest request = mapper.toEligibilityRequest(student, posting, List.of(), today());
        assertEquals(2, request.priorInternships);
    }

    @Test void TC_APP_014_APP_09_withinSeatsUsesRemainingCapacity() {
        posting.setSeatsTaken(1);
        postings.save(posting);
        Application first = application(student, posting, ApplicationState.SUBMITTED, 90);
        Application second = application(student("3.10", List.of("Java")), posting, ApplicationState.SUBMITTED, 80);
        // A valid Engine returns as many aboveCut IDs as the caller's supplied seats.
        when(engine.rank(any())).thenAnswer(invocation -> {
            RankRequest r = invocation.getArgument(0);
            List<Long> ids = List.of(first.getId(), second.getId());
            return new RankResult(ids, ids.subList(0, Math.min(r.seats, ids.size())));
        });
        assertEquals(1, ranking.rank(posting).stream().filter(RankingService.RankedCandidate::aboveCut).count());
    }

    @Test void TC_APP_015_APP_10_studentListIsPaginatedAtTwenty() {
        for (int i = 0; i < 21; i++) application(student, posting, ApplicationState.SUBMITTED, 70);
        assertEquals(20, service.forStudent(student, 0).getNumberOfElements());
        assertEquals(1, service.forStudent(student, 1).getNumberOfElements());
        assertEquals(21, service.forStudent(student, 0).getTotalElements());
    }

    @Test void TC_APP_016_APP_02_goodStandingSixthApplicationIsRefused() {
        for (int i = 0; i < 5; i++) application(student,
                openPosting(company, "Existing " + i, List.of("Java"), 1), ApplicationState.SUBMITTED, 70);
        assertThrows(BusinessRuleException.class, () -> service.submit(owner, posting.getId(), "x".repeat(100)));
        assertEquals(5, applications.count());
    }

    @Test void TC_APP_017_APP_04_ineligibleSubmissionStoresNothing() {
        when(engine.checkEligibility(any())).thenReturn(new EligibilityResult(false, List.of("GPA too low", "CV missing")));
        NotEligibleException e = assertThrows(NotEligibleException.class,
                () -> service.submit(owner, posting.getId(), "x".repeat(100)));
        assertEquals(List.of("GPA too low", "CV missing"), e.getReasons());
        assertEquals(0, applications.count());
    }

    @Test void TC_APP_023_APP_01_POS_04_deadlineTodayStillAccepts() {
        posting.setDeadline(today());
        postings.save(posting);
        Application result = assertDoesNotThrow(() -> service.submit(owner, posting.getId(), "x".repeat(100)));
        assertEquals(ApplicationState.SUBMITTED, result.getState());
    }

    @Test void TC_APP_024_APP_06_rejectedCannotBeShortlisted() {
        Application a = application(student, posting, ApplicationState.REJECTED, 90);
        assertThrows(BusinessRuleException.class, () -> service.shortlist(recruiter, a.getId(), null));
        assertEquals(ApplicationState.REJECTED, applications.findById(a.getId()).orElseThrow().getState());
    }

    @Test void TC_APP_025_APP_04_matchCacheSeparatesDifferentStudentSkills() {
        when(engine.match(any())).thenAnswer(invocation -> {
            MatchRequest r = invocation.getArgument(0);
            boolean matches = r.studentSkills.contains("Java");
            return new MatchResult(matches ? 70 : 0, matches ? List.of("Java") : List.of(),
                    matches ? List.of() : List.of("Java"), List.of());
        });
        assertEquals(70, matchScores.score(List.of("Java"), posting));
        assertEquals(0, matchScores.score(List.of("SQL"), posting));
    }
}
