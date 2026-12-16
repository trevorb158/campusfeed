package com.campusfeed.api.staff;

import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.*;

import com.campusfeed.api.auth.AuthService;
import com.campusfeed.api.domain.*;
import com.campusfeed.api.repository.StudyLevelRepository;
import com.campusfeed.api.repository.UserAccountRepository;
import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.server.ResponseStatusException;

class StudentManagementTests {
    private final AuthService auth = mock(AuthService.class);
    private final UserAccountRepository users = mock(UserAccountRepository.class);
    private final StudyLevelRepository levels = mock(StudyLevelRepository.class);
    private final PasswordEncoder passwords = mock(PasswordEncoder.class);
    private final StudentManagementService service = new StudentManagementService(auth, users, levels, passwords);

    @Test
    void nonHodCannotListStudents() {
        var actor = mock(UserAccount.class);
        when(auth.activeAccount(1L)).thenReturn(actor);
        when(actor.getRole()).thenReturn(AccountRole.SUPER_ADMIN);
        assertThatThrownBy(() -> service.list(1L, 0)).isInstanceOfSatisfying(ResponseStatusException.class,
                ex -> org.assertj.core.api.Assertions.assertThat(ex.getStatusCode()).isEqualTo(HttpStatus.FORBIDDEN));
        verifyNoInteractions(users);
    }

    @Test
    void hodCannotUpdateAStudentOutsideTheirDepartment() {
        var actor = mock(UserAccount.class);
        var department = mock(Department.class);
        when(auth.activeAccount(1L)).thenReturn(actor);
        when(actor.getRole()).thenReturn(AccountRole.DEPT_ADMIN);
        when(actor.getDepartment()).thenReturn(department);
        when(department.getId()).thenReturn(3L);
        when(levels.findByCode("L4")).thenReturn(Optional.of(mock(StudyLevel.class)));
        var request = new StudentManagementRequest(null, "ICT-123", "Student", "L4",
                Gender.FEMALE, ResidenceStatus.HOSTEL, LoanStatus.HESLB, null);
        assertThatThrownBy(() -> service.save(1L, 9L, request)).isInstanceOfSatisfying(ResponseStatusException.class,
                ex -> org.assertj.core.api.Assertions.assertThat(ex.getStatusCode()).isEqualTo(HttpStatus.NOT_FOUND));
        verify(users).findByIdAndRoleAndDepartmentId(9L, AccountRole.STUDENT, 3L);
        verify(users, never()).saveAndFlush(any());
    }
}
