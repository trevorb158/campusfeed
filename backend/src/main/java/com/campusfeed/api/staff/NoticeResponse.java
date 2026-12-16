package com.campusfeed.api.staff;

import com.campusfeed.api.domain.*;
import java.time.LocalDateTime;

public record NoticeResponse(Long id, String title, String body, PostType type, PostStatus status,
                             Long departmentId, String levelCode, StudyCategory category, Gender gender,
                             ResidenceStatus residence, LoanStatus loanStatus, AudienceMode audienceMode,
                             LocalDateTime expiresAt, LocalDateTime publishedAt, boolean photoPresent) {
    static NoticeResponse from(Post post) {
        return new NoticeResponse(post.getId(), post.getTitle(), post.getBody(), post.getType(), post.getStatus(),
                post.getTargetDepartment() == null ? null : post.getTargetDepartment().getId(),
                post.getTargetLevel() == null ? null : post.getTargetLevel().getCode(), post.getTargetCategory(),
                post.getTargetGender(), post.getTargetResidence(), post.getTargetLoanStatus(), post.getAudienceMode(),
                post.getExpiresAt(), post.getPublishedAt(), post.isPhotoPresent());
    }
}
