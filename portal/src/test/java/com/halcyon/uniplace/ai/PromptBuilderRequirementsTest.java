package com.halcyon.uniplace.ai;

import com.halcyon.uniplace.domain.Company;
import com.halcyon.uniplace.domain.Posting;
import com.halcyon.uniplace.domain.Student;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.util.List;
import java.util.Locale;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class PromptBuilderRequirementsTest {
    private final PromptBuilder builder = new PromptBuilder();

    private static AiRequestContext context() {
        var student = new Student("20991234", "Fictional QA Student", "fixture@example.invalid",
                "BSc", new BigDecimal("3.61"), 60, 0);
        var posting = new Posting(new Company("Fixture", "Education", "qa@example.invalid"),
                "Data Intern", "");
        posting.setRequiredSkills(List.of("SQL"));
        return new AiRequestContext(student, posting, "I used SQL in a course project.");
    }

    @Test
    void providerMessagesExcludeStudentIdentityAndGpa() {
        var ctx = context();
        for (var prompts : List.of(builder.feedbackPrompt(ctx), builder.questionsPrompt(ctx))) {
            var content = prompts.toString();
            assertTrue(List.of("Fictional QA Student", "20991234", "fixture@example.invalid", "3.61")
                    .stream().noneMatch(content::contains), "AI-03: provider request includes fixture personal data");
        }
    }

    @Test
    void feedbackPromptExcludesInternalBusinessData() {
        var prompt = builder.feedbackPrompt(context()).get(0).content().toLowerCase(Locale.ROOT);
        assertTrue(List.of("qar 3,000", "score below 60").stream().noneMatch(prompt::contains),
                "AI-10: feedback instructions include unrelated allowance and rejection rules");
    }

    @Test
    void feedbackExampleMatchesIntegerScaleAndItemCounts() {
        var prompt = builder.feedbackPrompt(context()).get(0).content();
        assertFalse(prompt.matches("(?s).*\\\"score\\\"\\s*:\\s*\\d+\\.\\d+.*"),
                "AI-11: the example score is fractional");
        assertFalse(prompt.contains("exactly three strengths") && prompt.contains("1 to 5 strengths"),
                "AI-11: the strength-count instructions conflict");
    }

    @Test
    void recruiterPromptSpecifiesFiveQuestionsAndResponseField() {
        var prompt = builder.questionsPrompt(context()).get(0).content().toLowerCase(Locale.ROOT);
        assertTrue((prompt.contains("five") || prompt.matches("(?s).*\\b5\\b.*"))
                        && prompt.contains("\"questions\""),
                "AI-02/AI-11: the question count or JSON response field is missing");
    }
}
