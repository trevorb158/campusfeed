package com.campusfeed.api.meta;

import com.campusfeed.api.domain.Department;

public record DepartmentResponse(Long id, String code, String name) {
    static DepartmentResponse from(Department department) {
        return new DepartmentResponse(department.getId(), department.getCode(), department.getName());
    }
}
