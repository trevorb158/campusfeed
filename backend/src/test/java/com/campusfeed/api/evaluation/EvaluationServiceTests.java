package com.campusfeed.api.evaluation;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import com.campusfeed.api.domain.AccountRole;
import com.campusfeed.api.domain.UserAccount;
import com.campusfeed.api.repository.UserAccountRepository;
import java.util.Optional;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;
import tools.jackson.databind.json.JsonMapper;

class EvaluationServiceTests {
    private final UserAccountRepository users = mock(UserAccountRepository.class);
    private final EvaluationService service = new EvaluationService(users, JsonMapper.builder().build(), "");

    @Test
    void ictUnitCanReadAggregateResults() {
        UserAccount account = mock(UserAccount.class);
        when(account.getRole()).thenReturn(AccountRole.UNIT_ADMIN);
        when(account.canManageAccounts()).thenReturn(true);
        when(users.findByIdAndEnabledTrue(1L)).thenReturn(Optional.of(account));

        var summary = service.forStaff(1L);
        assertThat(summary.modelVersion()).isEqualTo(2);
        assertThat(summary.results()).containsKeys("legacy/dev", "audience/dev", "audience/demo", "audience/legacy");
        assertThat(summary.results().get("audience/dev").fields()).containsKey("loanStatus");
    }

    @Test
    void studentsAndUnavailableAccountsCannotReadResults() {
        UserAccount student = mock(UserAccount.class);
        when(student.getRole()).thenReturn(AccountRole.STUDENT);
        when(users.findByIdAndEnabledTrue(2L)).thenReturn(Optional.of(student));
        assertThatThrownBy(() -> service.forStaff(2L)).isInstanceOfSatisfying(ResponseStatusException.class,
                ex -> assertThat(ex.getStatusCode()).isEqualTo(HttpStatus.FORBIDDEN));
        assertThatThrownBy(() -> service.forStaff(3L)).isInstanceOfSatisfying(ResponseStatusException.class,
                ex -> assertThat(ex.getStatusCode()).isEqualTo(HttpStatus.UNAUTHORIZED));
    }

    @Test
    void otherStaffCannotReadResults() {
        var account = mock(UserAccount.class);
        when(account.getRole()).thenReturn(AccountRole.UNIT_ADMIN);
        when(users.findByIdAndEnabledTrue(4L)).thenReturn(Optional.of(account));
        assertThatThrownBy(() -> service.forStaff(4L)).isInstanceOfSatisfying(ResponseStatusException.class,
                ex -> assertThat(ex.getStatusCode()).isEqualTo(HttpStatus.FORBIDDEN));
    }

    @Test
    void optionalReviewedReportIsValidated(@TempDir Path directory) throws Exception {
        var mapper = JsonMapper.builder().build();
        var counts = new EvaluationService.FieldCounts(0, 0, 0, 0, 0, 0);
        var fields = Map.of("department", counts, "studyTarget", counts, "residence", counts,
                "loanStatus", counts, "gender", counts);
        var report = new EvaluationService.Reviewed(1, 2, "a".repeat(64), 1, 0, 0, fields,
                new EvaluationService.Routing(0, 0, 0, 1));
        Path file = directory.resolve("summary.json");
        Files.writeString(file, mapper.writeValueAsString(report));
        var account = mock(UserAccount.class);
        when(account.getRole()).thenReturn(AccountRole.UNIT_ADMIN);
        when(account.canManageAccounts()).thenReturn(true);
        when(users.findByIdAndEnabledTrue(1L)).thenReturn(Optional.of(account));
        var loaded = new EvaluationService(users, mapper, file.toString()).forStaff(1L);
        assertThat(loaded.reviewed().notices()).isEqualTo(1);

        var invalid = new EvaluationService.Reviewed(1, 2, "a".repeat(64), 1, 0, 0, fields,
                new EvaluationService.Routing(1, 0, 0, 0));
        Files.writeString(file, mapper.writeValueAsString(invalid));
        assertThatThrownBy(() -> new EvaluationService(users, mapper, file.toString()))
                .isInstanceOf(IllegalStateException.class);
    }
}
