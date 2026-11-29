package com.halcyon.uniplace.web;

import com.halcyon.uniplace.domain.*;
import com.halcyon.uniplace.support.IntegrationTest;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.test.web.servlet.MockMvc;
import java.util.List;
import static org.hamcrest.Matchers.containsString;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

/** HTTP/security integration checks with real local Spring services and isolated H2 data. */
@AutoConfigureMockMvc
class ApplicationsWebRequirementsTest extends IntegrationTest {
    @Autowired MockMvc mvc;
    Posting posting;
    Student student;
    User owner;
    @BeforeEach void fixtures() {
        posting = openPosting(company("Web QA", CompanyStatus.APPROVED), "Web QA Intern", List.of("Java"), 2);
        student = student("3.20", List.of("Java"));
        owner = studentUser(student);
    }

    @Test void TC_APP_019_USR_05_SEC_05_otherStudentCannotReadApplication() throws Exception {
        Application a = application(student, posting, ApplicationState.SUBMITTED, 70);
        User other = studentUser(student("3.00", List.of("Java")));
        mvc.perform(get("/applications/" + a.getId()).with(user(other.getUsername()).roles("STUDENT")))
                .andExpect(status().isForbidden());
    }

    @Test void TC_APP_020_USA_06_invalidLetterIsPreserved() throws Exception {
        mvc.perform(post("/postings/" + posting.getId() + "/apply").with(csrf())
                .with(user(owner.getUsername()).roles("STUDENT")).param("letter", "My short letter"))
                .andExpect(status().is3xxRedirection()).andExpect(flash().attribute("letter", "My short letter"));
    }

    @Test void TC_APP_021_USA_01_refusalExplainsLetterRule() throws Exception {
        mvc.perform(post("/postings/" + posting.getId() + "/apply").with(csrf())
                .with(user(owner.getUsername()).roles("STUDENT")).param("letter", "short"))
                .andExpect(flash().attribute("error", containsString("between 100 and 2000")));
    }

    @Test void TC_APP_022_SEC_02_applicationSubmissionRequiresCsrf() throws Exception {
        mvc.perform(post("/postings/" + posting.getId() + "/apply")
                .with(user(owner.getUsername()).roles("STUDENT")).param("letter", "x".repeat(100)))
                .andExpect(status().isForbidden());
    }
}
