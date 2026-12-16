package com.campusfeed.api.staff;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.*;

import com.campusfeed.api.domain.*;
import com.campusfeed.api.repository.*;
import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;

class StaffNoticeAutomaticTests {
    private final UserAccountRepository users = mock(UserAccountRepository.class);
    private final PostRepository posts = mock(PostRepository.class);
    private final DepartmentRepository departments = mock(DepartmentRepository.class);
    private final StudyLevelRepository levels = mock(StudyLevelRepository.class);
    private final AutomaticAudienceService automatic = mock(AutomaticAudienceService.class);
    private final StaffNoticeService service = new StaffNoticeService(users, posts, departments, levels, automatic);
    private final UserAccount author = mock(UserAccount.class);
    private Post post;

    @BeforeEach
    void setup() {
        when(author.getId()).thenReturn(1L);
        when(author.getRole()).thenReturn(AccountRole.SUPER_ADMIN);
        when(users.findByIdAndEnabledTrue(1L)).thenReturn(Optional.of(author));
        post = Post.draft(author);
        post.revise("Briefing", "ICT students should attend.", PostType.NEWS, null, null, null, null, null, null, null);
        post.setAudienceMode(AudienceMode.AUTO);
        when(posts.findLockedById(5L)).thenReturn(Optional.of(post));
    }

    @Test
    void automaticPublishStoresTheResolvedAudience() {
        Department department = mock(Department.class);
        when(department.getId()).thenReturn(4L);
        when(automatic.resolve("Briefing", "ICT students should attend."))
                .thenReturn(new AutomaticAudienceService.Selection(department, null, null, null, ResidenceStatus.HOSTEL, null));
        var result = service.publish(1L, 5L);
        assertThat(result.status()).isEqualTo(PostStatus.PUBLISHED);
        assertThat(result.departmentId()).isEqualTo(4L);
        assertThat(result.residence()).isEqualTo(ResidenceStatus.HOSTEL);
    }

    @Test
    void uncertainNoticeStaysInDrafts() {
        when(automatic.resolve(anyString(), anyString())).thenThrow(
                new ResponseStatusException(HttpStatus.CONFLICT, "Audience needs review"));
        assertThatThrownBy(() -> service.publish(1L, 5L)).isInstanceOf(ResponseStatusException.class);
        assertThat(post.getStatus()).isEqualTo(PostStatus.DRAFT);
    }

    @Test
    void departmentAdminCannotPublishOutsideTheirDepartment() {
        Department own = mock(Department.class);
        Department other = mock(Department.class);
        when(own.getId()).thenReturn(3L);
        when(other.getId()).thenReturn(4L);
        when(author.getRole()).thenReturn(AccountRole.DEPT_ADMIN);
        when(author.getDepartment()).thenReturn(own);
        when(automatic.resolve(anyString(), anyString()))
                .thenReturn(new AutomaticAudienceService.Selection(other, null, null, null, null, null));
        assertThatThrownBy(() -> service.publish(1L, 5L)).isInstanceOfSatisfying(ResponseStatusException.class,
                ex -> assertThat(ex.getStatusCode()).isEqualTo(HttpStatus.FORBIDDEN));
        assertThat(post.getStatus()).isEqualTo(PostStatus.DRAFT);
    }
}
