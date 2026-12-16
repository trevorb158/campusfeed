package com.campusfeed.api.feed;

import static org.assertj.core.api.Assertions.assertThat;

import com.campusfeed.api.domain.Gender;
import com.campusfeed.api.domain.LoanStatus;
import com.campusfeed.api.domain.Post;
import com.campusfeed.api.domain.PostType;
import com.campusfeed.api.domain.ResidenceStatus;
import com.campusfeed.api.domain.UserAccount;
import com.campusfeed.api.repository.DepartmentRepository;
import com.campusfeed.api.repository.PostRepository;
import com.campusfeed.api.repository.StudyLevelRepository;
import com.campusfeed.api.repository.UserAccountRepository;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Slice;
import org.springframework.transaction.annotation.Transactional;

/** Rolled back after each test, so it leaves no rows behind. Needs the MySQL environment variables. */
@SpringBootTest
@Transactional
class FeedPaginationTests {

    @Autowired UserAccountRepository users;
    @Autowired PostRepository posts;
    @Autowired DepartmentRepository departments;
    @Autowired StudyLevelRepository levels;
    @Autowired FeedService feed;

    @Test
    void noticesPublishedInTheSameSecondAreNeverDuplicatedOrSkippedAcrossPages() {
        String unique = UUID.randomUUID().toString().substring(0, 8);
        UserAccount student = users.saveAndFlush(UserAccount.registerStudent(
                "pagination-" + unique + "@campusfeed.test", "{noop}unused", "Pagination Probe", "PG-" + unique,
                departments.findAllByOrderByNameAsc().get(0), levels.findByCode("L4").orElseThrow(),
                Gender.MALE, ResidenceStatus.HOSTEL, LoanStatus.HESLB));

        LocalDateTime sameSecond = LocalDateTime.now().withNano(0);
        List<Long> published = new ArrayList<>();
        for (int i = 0; i < 45; i++) {
            Post post = Post.draft(student);
            post.revise("Same second " + i, "Pagination check", PostType.NEWS,
                    null, null, null, null, null, null, null);
            post.publish(sameSecond);
            published.add(posts.save(post).getId());
        }
        posts.flush();

        List<Long> seen = new ArrayList<>();
        int page = 0;
        Slice<Post> slice;
        do {
            slice = feed.forStudent(student.getId(), PageRequest.of(page++, 20));
            slice.forEach(post -> seen.add(post.getId()));
        } while (slice.hasNext());

        assertThat(seen).doesNotHaveDuplicates().containsAll(published);
    }
}
