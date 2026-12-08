package com.campusfeed.api.meta;

import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/meta")
public class MetaController {

    private final MetaService metaService;

    public MetaController(MetaService metaService) {
        this.metaService = metaService;
    }

    @GetMapping("/departments")
    public List<DepartmentResponse> departments() {
        return metaService.departments();
    }

    @GetMapping("/levels")
    public List<StudyLevelResponse> levels() {
        return metaService.levels();
    }
}
