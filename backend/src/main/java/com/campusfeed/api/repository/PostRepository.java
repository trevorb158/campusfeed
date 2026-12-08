package com.campusfeed.api.repository;

import com.campusfeed.api.domain.Post;
import com.campusfeed.api.domain.StudyCategory;
import com.campusfeed.api.domain.Gender;
import com.campusfeed.api.domain.ResidenceStatus;
import java.time.LocalDateTime;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Slice;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface PostRepository extends JpaRepository<Post, Long> {

    @Query("""
            select p from Post p
            join fetch p.author author
            left join fetch p.targetDepartment
            left join fetch p.targetLevel
            where p.status = com.campusfeed.api.domain.PostStatus.PUBLISHED
              and author.enabled = true
              and p.publishedAt is not null
              and (p.expiresAt is null or p.expiresAt > :now)
              and (p.archivedAt is null)
              and (p.targetDepartment is null or p.targetDepartment.id = :departmentId)
              and (p.targetLevel is null or p.targetLevel.code = :levelCode)
              and (p.targetCategory is null or p.targetCategory = :category)
              and (p.targetGender is null or p.targetGender = :gender)
              and (p.targetResidence is null or p.targetResidence = :residence)
            order by p.publishedAt desc
            """)
    Slice<Post> findEligibleForStudent(
            @Param("departmentId") Long departmentId,
            @Param("levelCode") String levelCode,
            @Param("category") StudyCategory category,
            @Param("gender") Gender gender,
            @Param("residence") ResidenceStatus residence,
            @Param("now") LocalDateTime now,
            Pageable pageable);
}
