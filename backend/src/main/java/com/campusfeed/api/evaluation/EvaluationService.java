package com.campusfeed.api.evaluation;

import com.campusfeed.api.domain.AccountRole;
import com.campusfeed.api.repository.UserAccountRepository;
import java.io.IOException;
import java.util.Map;
import java.util.Set;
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
    public record Summary(int modelVersion, Training training, Map<String, String> fingerprints,
                          Map<String, Result> results) {}

    private final UserAccountRepository users;
    private final Summary summary;

    public EvaluationService(UserAccountRepository users, ObjectMapper mapper) {
        this.users = users;
        try (var input = new ClassPathResource("ai-evaluation.json").getInputStream()) {
            this.summary = mapper.readValue(input, Summary.class);
            for (String engine : Set.of("legacy", "audience")) {
                for (String dataset : Set.of("dev", "demo", "legacy")) {
                    if (!summary.results().containsKey(engine + "/" + dataset)) {
                        throw new IllegalStateException("Incomplete AI evaluation summary");
                    }
                }
            }
        } catch (IOException ex) {
            throw new IllegalStateException("Cannot load AI evaluation summary", ex);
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
