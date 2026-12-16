package com.campusfeed.api.evaluation;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import com.campusfeed.api.domain.AccountRole;
import com.campusfeed.api.domain.UserAccount;
import com.campusfeed.api.repository.UserAccountRepository;
import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;
import tools.jackson.databind.json.JsonMapper;

class EvaluationServiceTests {
    private final UserAccountRepository users = mock(UserAccountRepository.class);
    private final EvaluationService service = new EvaluationService(users, JsonMapper.builder().build());

    @Test
    void enabledStaffCanReadAggregateResults() {
        UserAccount account = mock(UserAccount.class);
        when(account.getRole()).thenReturn(AccountRole.DEPT_ADMIN);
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
}
