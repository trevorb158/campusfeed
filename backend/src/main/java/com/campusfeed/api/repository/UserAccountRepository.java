package com.campusfeed.api.repository;

import com.campusfeed.api.domain.UserAccount;
import com.campusfeed.api.domain.AccountRole;
import java.util.Optional;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import jakarta.persistence.LockModeType;

public interface UserAccountRepository extends JpaRepository<UserAccount, Long> {
    Optional<UserAccount> findByIdAndEnabledTrue(Long id);
    Optional<UserAccount> findByEmail(String email);
    Optional<UserAccount> findByUsernameIgnoreCase(String username);
    Optional<UserAccount> findByRegistrationNumberIgnoreCase(String registrationNumber);
    Optional<UserAccount> findByIdAndRoleAndDepartmentId(Long id, AccountRole role, Long departmentId);
    Page<UserAccount> findByRoleAndDepartmentId(AccountRole role, Long departmentId, Pageable pageable);
    boolean existsByEmail(String email);
    boolean existsByRegistrationNumber(String registrationNumber);

    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select u from UserAccount u where u.id = :id")
    Optional<UserAccount> lockForPasswordReset(@Param("id") Long id);

    @Query("""
            select u from UserAccount u where u.enabled = true and u.canResetPasswords = false and u.canManageAccounts = false
            and (locate(lower(:query), lower(coalesce(u.registrationNumber, ''))) > 0
              or locate(lower(:query), lower(coalesce(u.username, ''))) > 0
              or locate(lower(:query), lower(u.fullName)) > 0)
            """)
    Page<UserAccount> searchPasswordResetAccounts(@Param("query") String query, Pageable pageable);

    @Query("""
            select u from UserAccount u where
            locate(lower(:query), lower(u.fullName)) > 0
            or locate(lower(:query), lower(coalesce(u.username, ''))) > 0
            or locate(lower(:query), lower(coalesce(u.registrationNumber, ''))) > 0
            """)
    Page<UserAccount> searchManagedAccounts(@Param("query") String query, Pageable pageable);
}
