package com.campusfeed.api.auth;

import com.campusfeed.api.domain.AccountRole;
import com.campusfeed.api.domain.UserAccount;

public record AccountResponse(Long id, String email, String fullName, AccountRole role,
                              Long departmentId, String departmentName, boolean canResetPasswords, boolean canManageAccounts) {
    public static AccountResponse from(UserAccount account) {
        var department = account.getDepartment();
        return new AccountResponse(account.getId(), account.getEmail(), account.getFullName(), account.getRole(),
                department == null ? null : department.getId(), department == null ? null : department.getName(),
                account.canResetPasswords(), account.canManageAccounts());
    }
}
