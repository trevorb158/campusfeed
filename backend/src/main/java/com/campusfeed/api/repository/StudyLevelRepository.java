package com.campusfeed.api.repository;

import com.campusfeed.api.domain.StudyLevel;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.Optional;

public interface StudyLevelRepository extends JpaRepository<StudyLevel, Long> {
    List<StudyLevel> findAllByOrderBySortOrderAsc();
    Optional<StudyLevel> findByCode(String code);
}
