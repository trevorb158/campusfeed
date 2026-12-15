import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, inject, input, output, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';

interface StaffAccount { fullName: string; role: string; departmentId: number | null; departmentName: string | null; }
interface Department { id: number; code: string; name: string; }
interface Level { code: string; displayName: string; category: string; }
interface Notice {
  id: number; title: string; body: string; type: string; status: string;
  departmentId: number | null; levelCode: string | null; category: string | null;
  gender: string | null; residence: string | null; expiresAt: string | null; publishedAt: string | null;
}
interface NoticeForm {
  title: string; body: string; type: string; departmentId: number | null;
  studyTarget: string; gender: string; residence: string; expiresAt: string;
}

@Component({
  selector: 'app-staff-workspace',
  imports: [FormsModule],
  templateUrl: './staff-workspace.html',
  styleUrl: './staff-workspace.css',
})
export class StaffWorkspace implements OnInit {
  private readonly http = inject(HttpClient);
  private readonly api = 'http://localhost:8080/api/staff/notices';
  readonly account = input.required<StaffAccount>();
  readonly departments = input.required<Department[]>();
  readonly levels = input.required<Level[]>();
  readonly signOut = output<void>();

  protected readonly notices = signal<Notice[]>([]);
  protected readonly busy = signal(false);
  protected readonly loading = signal(false);
  protected readonly error = signal('');
  protected readonly message = signal('');
  protected readonly editingId = signal<number | null>(null);
  protected readonly pending = signal<{ id: number; action: 'publish' | 'archive' } | null>(null);
  protected form: NoticeForm = this.emptyForm();

  ngOnInit(): void { this.reset(); this.reload(); }

  protected reload(): void {
    this.loading.set(true);
    this.error.set('');
    this.http.get<Notice[]>(this.api).subscribe({
      next: notices => { this.notices.set(notices); this.loading.set(false); },
      error: (error: HttpErrorResponse) => { this.loading.set(false); this.error.set(this.describe(error)); },
    });
  }

  protected reset(): void {
    this.editingId.set(null);
    this.form = this.emptyForm();
    if (this.account().role === 'DEPT_ADMIN') this.form.departmentId = this.account().departmentId;
    this.pending.set(null);
  }

  protected edit(notice: Notice): void {
    this.editingId.set(notice.id);
    this.form = {
      title: notice.title, body: notice.body, type: notice.type, departmentId: notice.departmentId,
      studyTarget: notice.levelCode ? `level:${notice.levelCode}` : notice.category ? `category:${notice.category}` : '',
      gender: notice.gender ?? '', residence: notice.residence ?? '', expiresAt: notice.expiresAt?.slice(0, 16) ?? '',
    };
    this.error.set('');
    this.message.set('Editing draft. Save your changes before publishing.');
    this.pending.set(null);
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    document.getElementById('notice-editor')?.scrollIntoView({ behavior: reducedMotion ? 'instant' : 'smooth', block: 'start' });
  }

  protected save(): void {
    if (this.busy()) return;
    this.error.set('');
    this.message.set('');
    this.busy.set(true);
    const [kind, value] = this.form.studyTarget.split(':');
    const payload = {
      title: this.form.title, body: this.form.body, type: this.form.type,
      departmentId: this.form.departmentId, levelCode: kind === 'level' ? value : null,
      category: kind === 'category' ? value : null, gender: this.form.gender || null,
      residence: this.form.residence || null, expiresAt: this.form.expiresAt || null,
    };
    const id = this.editingId();
    const request = id === null ? this.http.post<Notice>(this.api, payload) : this.http.put<Notice>(`${this.api}/${id}`, payload);
    request.subscribe({
      next: () => { this.busy.set(false); this.reset(); this.message.set('Draft saved. Review it below before publishing.'); this.reload(); },
      error: (error: HttpErrorResponse) => { this.busy.set(false); this.error.set(this.describe(error)); },
    });
  }

  protected act(): void {
    const action = this.pending();
    if (!action || this.busy()) return;
    this.busy.set(true);
    this.error.set('');
    this.message.set('');
    this.http.post<Notice>(`${this.api}/${action.id}/${action.action}`, {}).subscribe({
      next: () => {
        this.busy.set(false);
        this.pending.set(null);
        if (this.editingId() === action.id) this.reset();
        this.message.set(action.action === 'publish' ? 'Notice published to its eligible audience.' : 'Notice archived.');
        this.reload();
      },
      error: (error: HttpErrorResponse) => { this.busy.set(false); this.pending.set(null); this.error.set(this.describe(error)); },
    });
  }

  protected audienceText(notice: Notice): string {
    const department = this.departments().find(d => d.id === notice.departmentId)?.name;
    const level = this.levels().find(l => l.code === notice.levelCode)?.displayName;
    return [department, level ?? notice.category, notice.gender, notice.residence].filter(Boolean).join(' · ') || 'All students';
  }

  private emptyForm(): NoticeForm {
    return { title: '', body: '', type: 'NEWS', departmentId: null, studyTarget: '', gender: '', residence: '', expiresAt: '' };
  }

  private describe(error: HttpErrorResponse): string {
    return error.error?.detail ?? error.error?.message ?? 'The request failed. Check your connection and notice details.';
  }
}
