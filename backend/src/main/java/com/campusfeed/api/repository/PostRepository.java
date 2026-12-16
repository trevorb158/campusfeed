package com.campusfeed.api.repository;

import com.campusfeed.api.domain.Post;
import com.campusfeed.api.domain.StudyCategory;
import com.campusfeed.api.domain.Gender;
import com.campusfeed.api.domain.ResidenceStatus;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Slice;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import jakarta.persistence.LockModeType;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface PostRepository extends JpaRepository<Post, Long> {

    @Query("""
            select p from Post p join fetch p.author
            left join fetch p.targetDepartment left join fetch p.targetLevel
            where p.author.id = :authorId order by p.createdAt desc, p.id desc
            """)
    List<Post> findByAuthor(@Param("authorId") Long authorId);

    @Query("""
            select p from Post p join fetch p.author
            left join fetch p.targetDepartment left join fetch p.targetLevel where p.id = :id
            """)
    Optional<Post> findWithAudience(@Param("id") Long id);

    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select p from Post p where p.id = :id")
    Optional<Post> findLockedById(@Param("id") Long id);

    @Query("""
            select p from Post p
            join fetch p.author author
            left join fetch author.department
            left join fetch p.targetDepartment
            left join fetch p.targetLevel
            where (:postId is null or p.id = :postId)
              and p.status = com.campusfeed.api.domain.PostStatus.PUBLISHED
              and author.enabled = true
              and p.publishedAt is not null
              and (p.expiresAt is null or p.expiresAt > :now)
              and (p.archivedAt is null)
              and (p.targetDepartment is null or p.targetDepartment.id = :departmentId)
              and (p.targetLevel is null or p.targetLevel.code = :levelCode)
              and (p.targetCategory is null or p.targetCategory = :category)
              and (p.targetGender is null or p.targetGender = :gender)
              and (p.targetResidence is null or p.targetResidence = :residence)
              and (p.targetLoanStatus is null or p.targetLoanStatus = :loanStatus)
            order by p.publishedAt desc, p.id desc
            """)
    Slice<Post> findEligibleForStudent(
            @Param("postId") Long postId,
            @Param("departmentId") Long departmentId,
            @Param("levelCode") String levelCode,
            @Param("category") StudyCategory category,
            @Param("gender") Gender gender,
            @Param("residence") ResidenceStatus residence,
            @Param("loanStatus") com.campusfeed.api.domain.LoanStatus loanStatus,
            @Param("now") LocalDateTime now,
            Pageable pageable);
}
