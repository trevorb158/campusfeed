package com.campusfeed.api.evaluation;

import com.campusfeed.api.domain.AccountRole;
import com.campusfeed.api.repository.UserAccountRepository;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
import java.util.Set;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ClassPathResource;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;
import tools.jackson.databind.ObjectMapper;

@Service
public class EvaluationService {
    public record Training(int notices, int seed, int epochs) {}
    public record FieldCounts(int targets, int suggested, int correct, int wrong, int invented, int missed) {}
    public record Result(int notices, int exact, int harmful, Map<String, FieldCounts> fields) {}
    public record Routing(int automatic, int exact, int incorrect, int review) {}
    public record Reviewed(int schemaVersion, int modelVersion, String modelFingerprint, int notices,
                           int exact, int harmful, Map<String, FieldCounts> fields, Routing routing) {}
    public record Summary(int modelVersion, Training training, Map<String, String> fingerprints,
                          Map<String, Result> results, Reviewed reviewed) {}

    private final UserAccountRepository users;
    private final Summary summary;

    public EvaluationService(UserAccountRepository users, ObjectMapper mapper,
                             @Value("${campusfeed.reviewed-evaluation:}") String reviewedPath) {
        this.users = users;
        try (var input = new ClassPathResource("ai-evaluation.json").getInputStream()) {
            Summary base = mapper.readValue(input, Summary.class);
            for (String engine : Set.of("legacy", "audience")) {
                for (String dataset : Set.of("dev", "demo", "legacy")) {
                    if (!base.results().containsKey(engine + "/" + dataset)) {
                        throw new IllegalStateException("Incomplete AI evaluation summary");
                    }
                }
            }
            Reviewed reviewed = null;
            if (!reviewedPath.isBlank()) {
                try (var local = Files.newInputStream(Path.of(reviewedPath))) {
                    reviewed = mapper.readValue(local, Reviewed.class);
                }
                validateReviewed(reviewed);
            }
            this.summary = new Summary(base.modelVersion(), base.training(), base.fingerprints(), base.results(), reviewed);
        } catch (IOException ex) {
            throw new IllegalStateException("Cannot load AI evaluation summary", ex);
        }
    }

    private static void validateReviewed(Reviewed report) {
        if (report == null || report.schemaVersion() != 1 || report.modelFingerprint() == null
                || !report.modelFingerprint().matches("[a-f0-9]{64}") || report.notices() < 1
                || report.exact() < 0 || report.exact() > report.notices()
                || report.harmful() < 0 || report.harmful() > report.notices()
                || report.fields() == null
                || !report.fields().keySet().equals(Set.of("department", "studyTarget", "residence", "loanStatus", "gender"))
                || report.routing() == null) {
            throw new IllegalStateException("Invalid reviewed evaluation summary");
        }
        for (FieldCounts field : report.fields().values()) {
            if (field == null || field.targets() < 0 || field.targets() > report.notices()
                    || field.suggested() < 0 || field.suggested() > report.notices()
                    || field.correct() < 0 || field.wrong() < 0 || field.invented() < 0 || field.missed() < 0
                    || field.suggested() != field.correct() + field.wrong() + field.invented()
                    || field.targets() != field.correct() + field.wrong() + field.missed()) {
                throw new IllegalStateException("Invalid reviewed field counts");
            }
        }
        Routing routing = report.routing();
        if (routing.automatic() < 0 || routing.exact() < 0 || routing.incorrect() < 0 || routing.review() < 0
                || routing.automatic() != routing.exact() + routing.incorrect()
                || report.notices() != routing.automatic() + routing.review()) {
            throw new IllegalStateException("Invalid reviewed routing counts");
        }
    }

    @Transactional(readOnly = true)
    public Summary forStaff(Long accountId) {
        var account = users.findByIdAndEnabledTrue(accountId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Account unavailable"));
        if (!Set.of(AccountRole.SUPER_ADMIN, AccountRole.DEPT_ADMIN, AccountRole.UNIT_ADMIN).contains(account.getRole())) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Staff access required");
        }
        return summary;
    }
}
