package com.campusfeed.api.auth;

import com.campusfeed.api.domain.Gender;
import com.campusfeed.api.domain.LoanStatus;
import com.campusfeed.api.domain.ResidenceStatus;
import com.campusfeed.api.domain.UserAccount;

public record StudentProfileResponse(
        Long id,
        String email,
        String fullName,
        String registrationNumber,
        Long departmentId,
        String departmentCode,
        String departmentName,
        String levelCode,
        String levelDisplayName,
        String studyCategory,
        Gender gender,
        ResidenceStatus residence,
        LoanStatus loanStatus,
        boolean residenceIsStudentDeclared) {

    public static StudentProfileResponse from(UserAccount account) {
        return new StudentProfileResponse(
                account.getId(),
                account.getEmail(),
                account.getFullName(),
                account.getRegistrationNumber(),
                account.getDepartment().getId(),
                account.getDepartment().getCode(),
                account.getDepartment().getName(),
                account.getLevel().getCode(),
                account.getLevel().getDisplayName(),
                account.getLevel().getCategory().name(),
                account.getGender(),
                account.getResidence(),
                account.getLoanStatus(),
                !account.isProfileReviewed());
    }
}
