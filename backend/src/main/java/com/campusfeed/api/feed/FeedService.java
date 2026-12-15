package com.campusfeed.api.feed;

import com.campusfeed.api.domain.AccountRole;
import com.campusfeed.api.domain.Post;
import com.campusfeed.api.domain.UserAccount;
import com.campusfeed.api.repository.PostRepository;
import com.campusfeed.api.repository.UserAccountRepository;
import java.time.LocalDateTime;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Slice;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class FeedService {

    private final UserAccountRepository userAccountRepository;
    private final PostRepository postRepository;

    public FeedService(UserAccountRepository userAccountRepository, PostRepository postRepository) {
        this.userAccountRepository = userAccountRepository;
        this.postRepository = postRepository;
    }

    @Transactional(readOnly = true)
    public boolean canReadPhoto(Long studentId, Long postId) {
        UserAccount student = userAccountRepository.findByIdAndEnabledTrue(studentId)
                .filter(account -> account.getRole() == AccountRole.STUDENT).orElse(null);
        if (student == null || student.getDepartment() == null || student.getLevel() == null
                || student.getGender() == null || student.getResidence() == null) return false;
        return postRepository.findEligibleForStudent(postId, student.getDepartment().getId(),
                student.getLevel().getCode(), student.getLevel().getCategory(), student.getGender(),
                student.getResidence(), student.getLoanStatus(), LocalDateTime.now(), org.springframework.data.domain.PageRequest.of(0, 1))
                .hasContent();
    }

    /**
     * Builds a feed only from a stored student profile. The caller must supply
     * the authenticated account ID when the authentication phase is added.
     */
    @Transactional(readOnly = true)
    public Slice<Post> forStudent(Long studentId, Pageable pageable) {
        UserAccount student = userAccountRepository.findByIdAndEnabledTrue(studentId)
                .filter(account -> account.getRole() == AccountRole.STUDENT)
                .orElseThrow(() -> new IllegalArgumentException("Enabled student account was not found"));

        if (student.getDepartment() == null || student.getLevel() == null
                || student.getGender() == null || student.getResidence() == null) {
            throw new IllegalStateException("Student audience profile is incomplete");
        }

        return postRepository.findEligibleForStudent(
                null, student.getDepartment().getId(),
                student.getLevel().getCode(),
                student.getLevel().getCategory(),
                student.getGender(),
                student.getResidence(),
                student.getLoanStatus(),
                LocalDateTime.now(),
                pageable);
    }
}
