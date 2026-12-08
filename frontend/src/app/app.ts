import { HttpClient } from '@angular/common/http';
import { Component, OnInit, inject, signal } from '@angular/core';

interface Department {
  id: number;
  code: string;
  name: string;
}

type StudyCategory = 'VETA' | 'DIPLOMA' | 'DEGREE';

interface StudyLevel {
  code: string;
  displayName: string;
  category: StudyCategory;
}

const META_API = 'http://localhost:8080/api/meta';

@Component({
  selector: 'app-root',
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App implements OnInit {
  private readonly http = inject(HttpClient);

  protected readonly departments = signal<Department[]>([]);
  protected readonly levels = signal<StudyLevel[]>([]);
  protected readonly loading = signal(true);
  protected readonly errorMessage = signal('');

  ngOnInit(): void {
    this.loadCatalog();
  }

  protected levelsFor(category: StudyCategory): StudyLevel[] {
    return this.levels().filter((level) => level.category === category);
  }

  protected loadCatalog(): void {
    this.loading.set(true);
    this.errorMessage.set('');

    this.http.get<Department[]>(`${META_API}/departments`).subscribe({
      next: (departments) => this.departments.set(departments),
      error: () => this.errorMessage.set('Could not load departments. Is the API running?'),
    });

    this.http.get<StudyLevel[]>(`${META_API}/levels`).subscribe({
      next: (levels) => {
        this.levels.set(levels);
        this.loading.set(false);
      },
      error: () => {
        this.errorMessage.set('Could not load study levels. Is the API running?');
        this.loading.set(false);
      },
    });
  }
}
