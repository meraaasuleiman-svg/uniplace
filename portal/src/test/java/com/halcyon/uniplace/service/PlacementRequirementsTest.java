package com.halcyon.uniplace.service;

import com.halcyon.uniplace.domain.ApplicationState;
import com.halcyon.uniplace.domain.CompanyStatus;
import com.halcyon.uniplace.engine.EngineClient;
import com.halcyon.uniplace.engine.EngineUnavailableException;
import com.halcyon.uniplace.repository.InterviewRepository;
import com.halcyon.uniplace.repository.OfferRepository;
import com.halcyon.uniplace.support.IntegrationTest;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.mock.mockito.MockBean;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

class PlacementRequirementsTest extends IntegrationTest {
    @Autowired InterviewService interviewService;
    @Autowired OfferService offerService;
    @Autowired InterviewRepository interviews;
    @Autowired OfferRepository offers;
    @Autowired SettingsService settings;
    @MockBean EngineClient engine;

    @Test
    void INT_TC_18_REL_01_engineUnavailableLeavesInterviewUnscheduled() {
        var company = company("Interview outage", CompanyStatus.APPROVED);
        var posting = openPosting(company, "Interview outage", List.of("SQL"), 2);
        var candidate = student("3.10", List.of("SQL"));
        var application = application(candidate, posting, ApplicationState.SHORTLISTED, 70);
        var recruiter = recruiter(company);
        when(engine.validateSlot(any())).thenThrow(new EngineUnavailableException());
        var failure = assertThrows(EngineUnavailableException.class, () -> interviewService.schedule(
                recruiter, application.getId(), LocalDate.of(2026, 11, 30), LocalTime.of(10, 0),
                LocalTime.of(11, 0), "Room 4"));
        assertAll(
                () -> assertTrue(failure.getMessage().contains("not available")),
                () -> assertEquals(0, interviews.count()),
                () -> assertEquals(ApplicationState.SHORTLISTED,
                        applications.findById(application.getId()).orElseThrow().getState()));
    }

    @Test
    void INT_TC_19_INT_01_missingLocationStopsBeforeEngineCall() {
        var company = company("Interview location", CompanyStatus.APPROVED);
        var posting = openPosting(company, "Interview location", List.of("SQL"), 2);
        var candidate = student("3.10", List.of("SQL"));
        var application = application(candidate, posting, ApplicationState.SHORTLISTED, 70);
        var recruiter = recruiter(company);
        var failure = assertThrows(BusinessRuleException.class, () -> interviewService.schedule(
                recruiter, application.getId(), LocalDate.of(2026, 11, 30), LocalTime.of(10, 0),
                LocalTime.of(11, 0), " "));
        assertTrue(failure.getMessage().contains("location"));
        verify(engine, never()).validateSlot(any());
        assertEquals(0, interviews.count());
    }

    @Test
    void OFF_TC_26_OFF_02_configuredWindowIsAddedToIssueTime() {
        settings.set(SettingsService.OFFER_RESPONSE_HOURS, "3");
        var issued = LocalDateTime.of(2026, 11, 30, 14, 15);
        assertEquals(issued.plusHours(3), offerService.responseDeadline(issued));
    }

    @Test
    void OFF_TC_27_REL_01_unavailableAllowanceRefusesAcceptanceWithoutPersistingIt() {
        var company = company("Offer outage", CompanyStatus.APPROVED);
        var posting = openPosting(company, "Offer outage", List.of("SQL"), 2);
        var candidate = student("3.10", List.of("SQL"));
        var application = application(candidate, posting, ApplicationState.INTERVIEW, 70);
        var owner = studentUser(candidate);
        var offer = offerService.issue(recruiter(company), application.getId(), offerService.formFor(application));
        when(engine.allowance(any())).thenThrow(new EngineUnavailableException());
        assertAll(
                () -> assertThrows(EngineUnavailableException.class, () -> offerService.accept(owner, offer.getId())),
                () -> assertEquals(ApplicationState.OFFERED,
                        applications.findById(application.getId()).orElseThrow().getState()),
                () -> assertEquals(0, postings.findById(posting.getId()).orElseThrow().getSeatsTaken()));
    }
}
