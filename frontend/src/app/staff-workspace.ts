import { API } from './api-path';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Component, ElementRef, HostListener, OnDestroy, OnInit, ViewChild, inject, input, output, signal } from '@angular/core';
import { DatePipe, TitleCasePipe } from '@angular/common';
import { NoticePhoto } from './notice-photo';
import { AiEvaluation } from './ai-evaluation';
import { HodStudents } from './hod-students';
import { PasswordResets } from './password-resets';
import { AccountManagement } from './account-management';
import { FormsModule } from '@angular/forms';

interface StaffAccount { fullName: string; role: string; departmentId: number | null; departmentName: string | null; canResetPasswords: boolean; canManageAccounts: boolean; }
interface Department { id: number; code: string; name: string; }
interface Level { code: string; displayName: string; category: string; }
interface Notice {
  id: number; title: string; body: string; type: string; status: string; photoPresent: boolean;
  departmentId: number | null; levelCode: string | null; category: string | null;
  gender: string | null; residence: string | null; loanStatus: string | null; expiresAt: string | null; publishedAt: string | null;
  audienceMode: 'AUTO' | 'MANUAL';
}
interface Prediction { value: string; confidence: number; evidence?: string; }
interface Suggestions {
  department: { id: number; code: string; confidence: number; evidence?: string } | null;
  studyTarget: Prediction | null;
  residence: Prediction | null;
  loanStatus: Prediction | null;
  notes?: string[];
}
interface NoticeForm {
  title: string; body: string; type: string; departmentId: number | null;
  studyTarget: string; gender: string; residence: string; loanStatus: string; expiresAt: string;
}

@Component({
  selector: 'app-staff-workspace',
  imports: [FormsModule, DatePipe, TitleCasePipe, NoticePhoto, AiEvaluation, HodStudents, PasswordResets, AccountManagement],
  templateUrl: './staff-workspace.html',
  styleUrl: './staff-workspace.css',
})
export class StaffWorkspace implements OnInit, OnDestroy {
  private readonly http = inject(HttpClient);
  private readonly api = `${API}/staff/notices`;
  readonly account = input.required<StaffAccount>();
  readonly departments = input.required<Department[]>();
  readonly levels = input.required<Level[]>();
  readonly signOut = output<void>();
  protected readonly page = signal<'new' | 'notices' | 'evaluation' | 'students' | 'passwords' | 'accounts'>('new');
  protected readonly automatic = signal(true);
  protected readonly reviewRequired = signal(false);
  protected readonly reviewed = signal(false);

  protected readonly photoFile = signal<File | null>(null);
  protected readonly photoPreview = signal('');
  protected readonly existingPhoto = signal(false);
  protected readonly suggestions = signal<Suggestions | null>(null);
  protected readonly suggesting = signal(false);
  protected readonly suggestionMessage = signal('');
  @ViewChild("photoInput") private photoInput?: ElementRef<HTMLInputElement>;
  private suggestionVersion = 0;
  protected readonly notices = signal<Notice[]>([]);
  protected readonly busy = signal(false);
  protected readonly loading = signal(false);
  protected readonly error = signal('');
  protected readonly message = signal('');
  protected readonly editingId = signal<number | null>(null);
  protected readonly pending = signal<{ id: number; action: 'publish' | 'archive' } | null>(null);
  protected form: NoticeForm = this.emptyForm();

  ngOnInit(): void { this.reset(); this.readRoute(); this.reload(); }

  @HostListener('window:hashchange')
  protected readRoute(): void {
    const route = window.location.hash;
    if (route === '#/staff/notices') this.page.set('notices');
    else if (route === '#/staff/evaluation' && this.account().canManageAccounts) this.page.set('evaluation');
    else if (route === '#/staff/accounts' && this.account().canManageAccounts) this.page.set('accounts');
    else if (route === '#/staff/students' && this.account().role === 'DEPT_ADMIN') this.page.set('students');
    else if (route === '#/staff/passwords' && this.account().canResetPasswords) this.page.set('passwords');
    else this.page.set('new');
  }

  protected navigate(page: 'new' | 'notices' | 'evaluation' | 'students' | 'passwords' | 'accounts'): void {
    this.page.set(page);
    window.location.hash = '/staff/' + page;
    window.scrollTo({ top: 0, behavior: 'instant' });
  }

  protected reload(): void {
    this.loading.set(true);
    this.error.set('');
    this.http.get<Notice[]>(this.api).subscribe({
      next: notices => { this.notices.set(notices); this.loading.set(false); },
      error: (error: HttpErrorResponse) => { this.loading.set(false); this.error.set(this.describe(error)); },
    });
  }

  protected selectPhoto(event: Event): void {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0] ?? null;
    this.clearPhotoSelection();
    if (!file) return;
    if (!['image/jpeg', 'image/png'].includes(file.type) || file.size > 5 * 1024 * 1024) {
      input.value = '';
      this.error.set('Choose a JPEG or PNG up to 5 MB.');
      return;
    }
    this.error.set('');
    this.photoFile.set(file);
    this.photoPreview.set(URL.createObjectURL(file));
  }

  private clearPhotoSelection(): void {
    if (this.photoPreview()) URL.revokeObjectURL(this.photoPreview());
    this.photoPreview.set('');
    this.photoFile.set(null);
  }

  protected removePhoto(): void {
    const id = this.editingId();
    if (id === null || this.busy()) return;
    this.busy.set(true);
    this.http.delete(`${this.api}/${id}/photo`).subscribe({
      next: () => { this.busy.set(false); this.existingPhoto.set(false); this.clearPhotoSelection(); this.message.set('Photo removed from draft.'); this.reload(); },
      error: (error: HttpErrorResponse) => { this.busy.set(false); this.error.set(this.describe(error)); },
    });
  }

  ngOnDestroy(): void { this.clearPhotoSelection(); }

  protected clearSuggestions(): void {
    this.suggestionVersion++;
    this.suggestions.set(null);
    this.suggestionMessage.set('');
  }

  protected requestSuggestions(): void {
    if (this.suggesting() || !this.form.title.trim() || !this.form.body.trim()) return;
    this.clearSuggestions();
    const version = this.suggestionVersion;
    this.suggesting.set(true);
    this.http.post<Suggestions>(`${API}/staff/audience-suggestions`, {
      title: this.form.title, body: this.form.body,
    }).subscribe({
      next: result => {
        this.suggesting.set(false);
        if (version !== this.suggestionVersion) return;
        this.suggestions.set(result);
        if (!result.department && !result.studyTarget && !result.residence && !result.loanStatus) {
          this.suggestionMessage.set('No confident suggestions. Select the audience manually.');
        }
      },
      error: (error: HttpErrorResponse) => {
        this.suggesting.set(false);
        if (version === this.suggestionVersion) this.suggestionMessage.set(this.describe(error));
      },
    });
  }

  protected applySuggestions(): void {
    const suggestion = this.suggestions();
    if (!suggestion) return;
    if (suggestion.department && this.account().role !== 'DEPT_ADMIN') {
      this.form.departmentId = suggestion.department.id;
    }
    if (suggestion.studyTarget) this.form.studyTarget = suggestion.studyTarget.value;
    if (suggestion.residence) this.form.residence = suggestion.residence.value;
    if (suggestion.loanStatus) this.form.loanStatus = suggestion.loanStatus.value;
    this.suggestions.set(null);
    this.suggestionMessage.set('Suggestions applied. Review the audience fields before saving.');
  }

  protected studySuggestionLabel(value: string): string {
    const [kind, code] = value.split(':');
    if (kind === 'level') return this.levels().find(level => level.code === code)?.displayName ?? code;
    return code === 'VETA' ? 'VETA' : code === 'DIPLOMA' ? 'Diploma' : 'Degree';
  }

  protected loanLabel(value: string): string {
    return value === 'HESLB' ? 'HESLB loan' : value === 'PRIVATE' ? 'Private'
      : value === 'GOVERNMENT_SPONSORED' ? 'Government sponsored'
      : value === 'NO_LOAN' ? 'No student loan (previous)' : 'Other loan (previous)';
  }

  protected percent(confidence: number): string { return Math.round(confidence * 100) + '%'; }

  protected reset(): void {
    if (this.photoInput) this.photoInput.nativeElement.value = '';
    this.clearSuggestions();
    this.clearPhotoSelection();
    this.existingPhoto.set(false);
    this.editingId.set(null);
    this.automatic.set(true);
    this.reviewRequired.set(false);
    this.reviewed.set(false);
    this.form = this.emptyForm();
    if (this.account().role === 'DEPT_ADMIN') this.form.departmentId = this.account().departmentId;
    this.pending.set(null);
  }

  protected edit(notice: Notice): void {
    this.navigate('new');
    if (this.photoInput) this.photoInput.nativeElement.value = '';
    this.clearSuggestions();
    this.clearPhotoSelection();
    this.existingPhoto.set(notice.photoPresent);
    this.editingId.set(notice.id);
    this.automatic.set(notice.audienceMode === 'AUTO');
    this.reviewRequired.set(false);
    this.reviewed.set(false);
    this.form = {
      title: notice.title, body: notice.body, type: notice.type, departmentId: notice.departmentId,
      studyTarget: notice.levelCode ? `level:${notice.levelCode}` : notice.category ? `category:${notice.category}` : '',
      gender: notice.gender ?? '', residence: notice.residence ?? '', loanStatus: notice.loanStatus ?? '', expiresAt: notice.expiresAt?.slice(0, 16) ?? '',
    };
    this.error.set('');
    this.message.set('Editing draft. Save your changes before publishing.');
    this.pending.set(null);
  }

  protected validAudience(): boolean {
    return ['', 'MALE', 'FEMALE'].includes(this.form.gender)
      && ['', 'PRIVATE', 'HESLB', 'GOVERNMENT_SPONSORED'].includes(this.form.loanStatus);
  }

  protected save(publish = false): void {
    if (this.busy() || !this.form.title.trim() || !this.form.body.trim() || (!this.automatic() && !this.validAudience())) return;
    if (publish && !this.automatic() && this.reviewRequired() && !this.reviewed()) return;
    this.error.set('');
    this.message.set('');
    this.busy.set(true);
    const [kind, value] = this.form.studyTarget.split(':');
    const payload = {
      title: this.form.title, body: this.form.body, type: this.form.type,
      audienceMode: this.automatic() ? 'AUTO' : 'MANUAL',
      departmentId: this.automatic() ? null : this.form.departmentId, levelCode: !this.automatic() && kind === 'level' ? value : null,
      category: !this.automatic() && kind === 'category' ? value : null, gender: this.automatic() ? null : this.form.gender || null,
      residence: this.automatic() ? null : this.form.residence || null,
      loanStatus: this.automatic() ? null : this.form.loanStatus || null, expiresAt: this.form.expiresAt || null,
    };
    const id = this.editingId();
    const request = id === null ? this.http.post<Notice>(this.api, payload) : this.http.put<Notice>(`${this.api}/${id}`, payload);
    request.subscribe({
      next: saved => {
        this.editingId.set(saved.id);
        const finish = () => publish ? this.publishSaved(saved.id) : this.finishSave();
        const file = this.photoFile();
        if (!file) { finish(); return; }
        const data = new FormData();
        data.append('file', file);
        this.editingId.set(saved.id);
        this.http.put(`${this.api}/${saved.id}/photo`, data).subscribe({
          next: () => { this.clearPhotoSelection(); this.existingPhoto.set(true); finish(); },
          error: (error: HttpErrorResponse) => {
            this.busy.set(false);
            this.error.set('Draft saved, but photo upload failed. ' + this.describe(error));
            this.reloadNoticesAfterPhotoError();
          },
        });
      },
      error: (error: HttpErrorResponse) => { this.busy.set(false); this.error.set(this.describe(error)); },
    });
  }

  private publishSaved(id: number): void {
    this.http.post<Notice>(`${this.api}/${id}/publish`, {}).subscribe({
      next: notice => {
        this.busy.set(false);
        this.reset();
        this.message.set('Notice published to ' + this.audienceText(notice) + '.');
        this.reload();
        this.navigate('notices');
      },
      error: (error: HttpErrorResponse) => {
        this.busy.set(false);
        if (this.automatic() && (error.status === 409 || error.status === 503 || error.status === 403)) {
          this.automatic.set(false);
          this.reviewRequired.set(true);
          this.reviewed.set(false);
          this.form.departmentId = this.account().role === 'DEPT_ADMIN' ? this.account().departmentId : null;
          this.form.studyTarget = ''; this.form.gender = ''; this.form.residence = ''; this.form.loanStatus = '';
          this.error.set('Draft kept for manual audience review. ' + this.describe(error));
        } else this.error.set(this.describe(error));
        this.reloadNoticesAfterPhotoError();
      },
    });
  }

  private finishSave(): void {
    this.busy.set(false);
    this.reset();
    this.message.set('Draft saved. Review it below before publishing.');
    this.reload();
    this.navigate('notices');
  }

  private reloadNoticesAfterPhotoError(): void {
    // Keep the upload selection and error visible while refreshing the saved draft list.
    this.http.get<Notice[]>(this.api).subscribe({
      next: notices => this.notices.set(notices),
      error: () => {},
    });
  }

  protected publishDraft(notice: Notice): void {
    if (this.busy()) return;
    this.pending.set({ id: notice.id, action: 'publish' });
    if (notice.audienceMode === 'AUTO') this.act();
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
      error: (error: HttpErrorResponse) => {
        this.busy.set(false); this.pending.set(null);
        const notice = this.notices().find(item => item.id === action.id);
        if (action.action === 'publish' && notice?.audienceMode === 'AUTO' && [403, 409, 503].includes(error.status)) {
          this.edit(notice);
          this.automatic.set(false);
          this.reviewRequired.set(true);
          this.error.set('Draft kept for manual audience review. ' + this.describe(error));
        } else this.error.set(this.describe(error));
      },
    });
  }

  protected audienceText(notice: Notice): string {
    if (notice.status === 'DRAFT' && notice.audienceMode === 'AUTO') return 'Automatic selection on publish';
    const names: Record<string, string> = {
      MALE: 'Male', FEMALE: 'Female', OTHER: 'Other (previous)', HOSTEL: 'College hostel', NON_HOSTEL: 'Outside hostel',
      VETA: 'VETA', DIPLOMA: 'Diploma', DEGREE: 'Degree',
    };
    const department = this.departments().find(d => d.id === notice.departmentId)?.name;
    const level = this.levels().find(l => l.code === notice.levelCode)?.displayName;
    const label = (value: string | null) => (value ? names[value] ?? value : null);
    return [department, level ?? label(notice.category), label(notice.gender), label(notice.residence),
      notice.loanStatus ? this.loanLabel(notice.loanStatus) : null].filter(Boolean).join(' · ') || 'All students';
  }

  protected confirmText(notice: Notice, action: 'publish' | 'archive'): string {
    if (action === 'archive') return 'Archive this notice? It will no longer appear in student feeds.';
    if (notice.audienceMode === 'AUTO') return 'Publish this draft using automatic audience selection? Unclear audiences will remain in drafts.';
    const audience = this.audienceText(notice);
    return audience === 'All students'
      ? 'Publish this draft to ALL students? No audience restriction is selected, so every student will see it.'
      : `Publish this draft to: ${audience}? Only students matching every selected field will see it.`;
  }

  private emptyForm(): NoticeForm {
    return { title: '', body: '', type: 'NEWS', departmentId: null, studyTarget: '', gender: '', residence: '', loanStatus: '', expiresAt: '' };
  }

  private describe(error: HttpErrorResponse): string {
    return error.error?.detail ?? error.error?.message ?? 'The request failed. Check your connection and notice details.';
  }
}
