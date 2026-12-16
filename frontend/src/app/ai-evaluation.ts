import { API } from './api-path';
import { DecimalPipe } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { Component, OnInit, inject, signal } from '@angular/core';

type Dataset = 'dev' | 'demo' | 'legacy' | 'reviewed';
type Engine = 'legacy' | 'audience';
interface FieldCounts {
  targets: number; suggested: number; correct: number; wrong: number; invented: number; missed: number;
}
interface EvaluationResult {
  notices: number; exact: number; harmful: number; fields: Record<string, FieldCounts>;
}
interface ReviewedResult extends EvaluationResult {
  schemaVersion: number; modelVersion: number; modelFingerprint: string;
  routing: { automatic: number; exact: number; incorrect: number; review: number };
}
interface EvaluationSummary {
  modelVersion: number;
  training: { notices: number; seed: number; epochs: number };
  fingerprints: Record<string, string>;
  results: Record<string, EvaluationResult>;
  reviewed?: ReviewedResult | null;
}

@Component({
  selector: 'app-ai-evaluation',
  imports: [DecimalPipe],
  templateUrl: './ai-evaluation.html',
  styleUrl: './ai-evaluation.css',
})
export class AiEvaluation implements OnInit {
  private readonly http = inject(HttpClient);
  protected readonly summary = signal<EvaluationSummary | null>(null);
  protected readonly loading = signal(true);
  protected readonly error = signal(false);
  protected readonly dataset = signal<Dataset>('dev');
  protected readonly datasets: { id: Dataset; label: string; description: string }[] = [
    { id: 'dev', label: 'Development', description: 'Hand-written examples used during model development.' },
    { id: 'demo', label: 'Demo', description: 'Reviewed targets for the local demonstration notices.' },
    { id: 'legacy', label: 'Legacy', description: 'Earlier hand-written notices used to evaluate the previous model.' },
  ];
  protected readonly fields = [
    { id: 'department', label: 'Department' }, { id: 'studyTarget', label: 'Study group' },
    { id: 'residence', label: 'Residence' }, { id: 'loanStatus', label: 'Funding' },
  ];

  ngOnInit(): void { this.load(); }

  protected load(): void {
    this.loading.set(true);
    this.error.set(false);
    this.http.get<EvaluationSummary>(`${API}/staff/ai-evaluation`).subscribe({
      next: data => { this.summary.set(data); this.loading.set(false); },
      error: () => { this.summary.set(null); this.loading.set(false); this.error.set(true); },
    });
  }

  protected selectDataset(event: Event): void {
    const value = (event.target as HTMLSelectElement).value;
    if (value === 'dev' || value === 'demo' || value === 'legacy' || (value === 'reviewed' && this.summary()?.reviewed)) this.dataset.set(value);
  }

  protected result(engine: Engine): EvaluationResult | undefined {
    return this.summary()?.results[`${engine}/${this.dataset()}`];
  }

  protected currentResult(): EvaluationResult | undefined {
    return this.dataset() === 'reviewed' ? this.summary()?.reviewed ?? undefined : this.result('audience');
  }

  protected displayFields(): { id: string; label: string }[] {
    return this.dataset() === 'reviewed' ? [...this.fields, { id: 'gender', label: 'Gender' }] : this.fields;
  }

  protected description(): string {
    if (this.dataset() === 'reviewed') return 'Locally reviewed notices. Results reflect the labels supplied by the reviewer.';
    return this.datasets.find(item => item.id === this.dataset())?.description ?? '';
  }

  protected percent(numerator: number, denominator: number): string {
    return denominator ? Math.round(100 * numerator / denominator) + '%' : '—';
  }

  protected rate(numerator: number, denominator: number): number {
    return denominator ? 100 * numerator / denominator : 0;
  }
}
