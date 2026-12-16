package com.campusfeed.api.staff;

import com.campusfeed.api.domain.LoanStatus;
import com.campusfeed.api.domain.AudienceMode;
import com.campusfeed.api.domain.Gender;
import com.campusfeed.api.domain.PostType;
import com.campusfeed.api.domain.ResidenceStatus;
import com.campusfeed.api.domain.StudyCategory;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.time.LocalDateTime;

public record NoticeRequest(
        @NotBlank @Size(max = 180) String title,
        @NotBlank @Size(max = 10000) String body,
        @NotNull PostType type,
        Long departmentId,
        @Size(max = 10) String levelCode,
        StudyCategory category,
        Gender gender,
        ResidenceStatus residence,
        LoanStatus loanStatus,
        AudienceMode audienceMode,
        LocalDateTime expiresAt) {}
