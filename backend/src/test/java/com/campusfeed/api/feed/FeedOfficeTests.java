package com.campusfeed.api.feed;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.*;

import com.campusfeed.api.domain.Department;
import com.campusfeed.api.domain.Post;
import com.campusfeed.api.domain.UserAccount;
import org.junit.jupiter.api.Test;

class FeedOfficeTests {
    @Test
    void usesTheAssignedOfficeBeforeTheDepartment() {
        var post = mock(Post.class);
        var author = mock(UserAccount.class);
        when(post.getAuthor()).thenReturn(author);
        when(author.getOfficeName()).thenReturn("Registrar");
        assertThat(StudentFeedController.FeedItem.from(post).office()).isEqualTo("Registrar");
    }

    @Test
    void fallsBackToTheDepartmentOrCollegeAdministration() {
        var post = mock(Post.class);
        var author = mock(UserAccount.class);
        var department = mock(Department.class);
        when(post.getAuthor()).thenReturn(author);
        when(author.getDepartment()).thenReturn(department);
        when(department.getName()).thenReturn("Information and Communication Technology");
        assertThat(StudentFeedController.FeedItem.from(post).office())
                .isEqualTo("Information and Communication Technology");
        when(author.getDepartment()).thenReturn(null);
        assertThat(StudentFeedController.FeedItem.from(post).office()).isEqualTo("College administration");
    }
}
