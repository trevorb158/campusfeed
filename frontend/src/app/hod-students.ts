import { API } from './api-path';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, inject, input, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';

interface Level { code: string; displayName: string; }
interface Student {
  id: number; email: string | null; registrationNumber: string; fullName: string; levelCode: string;
  levelDisplayName: string; gender: string; residence: string; loanStatus: string;
  residenceIsStudentDeclared: boolean;
}
interface StudentPage { items: Student[]; page: number; totalPages: number; }

@Component({
  selector: 'app-hod-students',
  imports: [FormsModule],
  templateUrl: './hod-students.html',
  styleUrl: './hod-students.css',
})
export class HodStudents implements OnInit {
  readonly levels = input.required<Level[]>();
  readonly departmentName = input<string | null>(null);
  private readonly http = inject(HttpClient);
  protected readonly students = signal<Student[]>([]);
  protected readonly page = signal(0);
  protected readonly totalPages = signal(0);
  protected readonly editing = signal<number | null>(null);
  protected readonly showForm = signal(false);
  protected readonly busy = signal(false);
  protected readonly error = signal('');
  protected readonly message = signal('');
  protected form = this.emptyForm();

  ngOnInit(): void { this.load(0); }

  protected load(page: number): void {
    this.busy.set(true);
    this.error.set('');
    this.http.get<StudentPage>(`${API}/staff/students?page=${page}`).subscribe({
      next: result => {
        this.students.set(result.items); this.page.set(result.page);
        this.totalPages.set(result.totalPages); this.busy.set(false);
      },
      error: (error: HttpErrorResponse) => { this.busy.set(false); this.error.set(this.describe(error)); },
    });
  }

  protected create(): void {
    this.form = this.emptyForm(); this.editing.set(null); this.showForm.set(true);
    this.error.set(''); this.message.set('');
  }

  protected edit(student: Student): void {
    this.form = {
      email: student.email ?? '', registrationNumber: student.registrationNumber, fullName: student.fullName,
      levelCode: student.levelCode, gender: ['MALE', 'FEMALE'].includes(student.gender) ? student.gender : '',
      residence: student.residence,
      loanStatus: ['PRIVATE', 'HESLB', 'GOVERNMENT_SPONSORED'].includes(student.loanStatus) ? student.loanStatus : '',
      initialPassword: '',
    };
    this.editing.set(student.id); this.showForm.set(true); this.error.set(''); this.message.set('');
  }

  protected cancel(): void {
    this.form = this.emptyForm(); this.showForm.set(false); this.editing.set(null); this.error.set('');
  }

  protected save(): void {
    if (this.busy()) return;
    const id = this.editing();
    const { initialPassword, ...profile } = this.form;
    const payload = id === null ? { ...profile, initialPassword } : profile;
    this.busy.set(true); this.error.set(''); this.message.set('');
    const request = id === null ? this.http.post<Student>(`${API}/staff/students`, payload)
      : this.http.put<Student>(`${API}/staff/students/${id}`, payload);
    request.subscribe({
      next: () => {
        this.busy.set(false); this.cancel();
        this.message.set('Student details saved.'); this.load(0);
      },
      error: (error: HttpErrorResponse) => { this.busy.set(false); this.error.set(this.describe(error)); },
    });
  }

  private emptyForm() {
    return { email: '', registrationNumber: '', fullName: '', levelCode: '', gender: '',
      residence: 'HOSTEL', loanStatus: '', initialPassword: '' };
  }

  private describe(error: HttpErrorResponse): string {
    return error.error?.detail ?? 'Could not save or load student details. Please try again.';
  }
}
