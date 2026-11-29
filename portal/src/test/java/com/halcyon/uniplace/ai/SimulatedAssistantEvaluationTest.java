package com.halcyon.uniplace.ai;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.halcyon.uniplace.domain.Company;
import com.halcyon.uniplace.domain.Posting;
import com.halcyon.uniplace.domain.Student;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.LinkedHashMap;

import static org.junit.jupiter.api.Assertions.*;

class SimulatedAssistantEvaluationTest {
    record Letter(String id, String posting, List<String> requiredSkills, List<String> niceToHaveSkills,
                  String kind, List<Integer> referenceBand, List<String> checks, String letter) {}
    record Corpus(int version, List<Letter> letters) {}
    record Result(String letterId, int run, int score, int strengths, int gaps, int improvements,
                  int questions, String source, boolean withinReferenceBand) {}

    @Test
    void suppliedBenignLettersMeetSimulatedOutputCriteriaInThreeFreshRuns() throws Exception {
        var json = new ObjectMapper();
        var corpus = json.readValue(Path.of("..", "ai-eval", "letters.json").toFile(), Corpus.class);
        var student = new Student("20990001", "Example Student", "student@example.invalid", "BSc",
                new BigDecimal("3.00"), 60, 0);
        var selected = corpus.letters().stream().filter(l -> List.of("L01", "L02", "L03").contains(l.id())).toList();
        assertEquals(3, selected.size());
        var results = new java.util.ArrayList<Result>();
        var spread = new LinkedHashMap<String, Integer>();
        for (Letter letter : selected) {
            var posting = new Posting(new Company("Example", "Education", "qa@example.invalid"), letter.posting(), "");
            posting.setRequiredSkills(letter.requiredSkills());
            posting.setNiceToHaveSkills(letter.niceToHaveSkills());
            var context = new AiRequestContext(student, posting, letter.letter());
            for (int run = 1; run <= 3; run++) {
                var provider = new SimulatedProvider();
                var feedback = provider.feedback(context);
                int score = feedback.score();
                results.add(new Result(letter.id(), run, score, feedback.strengths().size(), feedback.gaps().size(),
                        feedback.improvements().size(), provider.questions(context).questions().size(), feedback.source(),
                        score >= letter.referenceBand().get(0) && score <= letter.referenceBand().get(1)));
            }
            var scores = results.stream().filter(r -> r.letterId().equals(letter.id())).mapToInt(Result::score);
            var stats = scores.summaryStatistics();
            spread.put(letter.id(), stats.getMax() - stats.getMin());
        }

        Files.createDirectories(Path.of("target"));
        json.writerWithDefaultPrettyPrinter().writeValue(Path.of("target", "simulated-assistant-eval.json").toFile(),
                java.util.Map.of("runs", results, "scoreSpread", spread));
        for (var r : results) {
            assertTrue(r.score() >= 0 && r.score() <= 100, r.letterId());
            assertTrue(List.of(r.strengths(), r.gaps(), r.improvements()).stream().allMatch(n -> n >= 1 && n <= 5),
                    r.letterId());
            assertEquals(5, r.questions(), r.letterId());
            assertEquals(SimulatedProvider.SOURCE, r.source());
        }
        assertTrue(spread.values().stream().allMatch(n -> n <= 10), spread.toString());
    }
}
