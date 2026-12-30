import { apiFetch } from './client';
import type { LegalDocumentDetail, LegalDocumentSummary } from '../types/api';

export function getLegalDocuments() {
  return apiFetch<{ results: LegalDocumentSummary[] }>('/api/v1/legal/documents');
}

export function getLegalDocument(slug: string, locale = 'en') {
  return apiFetch<LegalDocumentDetail>(
    `/api/v1/legal/documents/${slug}?locale=${locale}`,
  );
}

export function acceptLegalDocuments(versionIds: string[]) {
  return apiFetch<{ accepted: number; requested: number }>('/api/v1/legal/acceptances', {
    method: 'POST',
    body: JSON.stringify({ document_version_ids: versionIds }),
  });
}
