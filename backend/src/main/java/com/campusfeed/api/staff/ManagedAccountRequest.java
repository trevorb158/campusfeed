package com.campusfeed.api.staff;

import com.campusfeed.api.domain.*;
import jakarta.validation.constraints.*;

public record ManagedAccountRequest(
        @NotBlank @Size(max = 120) String fullName,
        @Email @Size(max = 254) String email,
        @NotNull AccountRole role,
        @Size(max = 80) String username,
        @Size(max = 40) String registrationNumber,
        @Size(max = 120) String officeName,
        Long departmentId,
        @Size(max = 10) String levelCode,
        Gender gender,
        ResidenceStatus residence,
        LoanStatus loanStatus,
        @NotNull Boolean enabled,
        @Size(min = 8, max = 72) String initialPassword) {}
