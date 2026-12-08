package com.campusfeed.api.meta;

import com.campusfeed.api.repository.DepartmentRepository;
import com.campusfeed.api.repository.StudyLevelRepository;
import java.util.List;
import org.springframework.stereotype.Service;

@Service
public class MetaService {

    private final DepartmentRepository departmentRepository;
    private final StudyLevelRepository studyLevelRepository;

    public MetaService(DepartmentRepository departmentRepository, StudyLevelRepository studyLevelRepository) {
        this.departmentRepository = departmentRepository;
        this.studyLevelRepository = studyLevelRepository;
    }

    public List<DepartmentResponse> departments() {
        return departmentRepository.findAllByOrderByNameAsc().stream()
                .map(DepartmentResponse::from)
                .toList();
    }

    public List<StudyLevelResponse> levels() {
        return studyLevelRepository.findAllByOrderBySortOrderAsc().stream()
                .map(StudyLevelResponse::from)
                .toList();
    }
}
