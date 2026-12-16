package com.campusfeed.api.repository;

import com.campusfeed.api.domain.UserAccount;
import com.campusfeed.api.domain.AccountRole;
import java.util.Optional;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;

public interface UserAccountRepository extends JpaRepository<UserAccount, Long> {
    Optional<UserAccount> findByIdAndEnabledTrue(Long id);
    Optional<UserAccount> findByEmail(String email);
    Optional<UserAccount> findByUsernameIgnoreCase(String username);
    Optional<UserAccount> findByRegistrationNumberIgnoreCase(String registrationNumber);
    Optional<UserAccount> findByIdAndRoleAndDepartmentId(Long id, AccountRole role, Long departmentId);
    Page<UserAccount> findByRoleAndDepartmentId(AccountRole role, Long departmentId, Pageable pageable);
    boolean existsByEmail(String email);
    boolean existsByRegistrationNumber(String registrationNumber);
}
