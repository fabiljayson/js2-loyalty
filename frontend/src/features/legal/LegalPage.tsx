import { useMutation, useQuery } from '@tanstack/react-query';
import { useState } from 'react';

import { acceptLegalDocuments, getLegalDocument, getLegalDocuments } from '../../api/legal';
import { PageHeader } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import { useSession } from '../../auth/session';

function LegalDocumentCard({ slug, locale }: { slug: string; locale: string }) {
  const doc = useQuery({
    queryKey: ['legal-document', slug, locale],
    queryFn: () => getLegalDocument(slug, locale),
  });

  if (doc.isPending) return <p className="text-foreground/60">Loading…</p>;
  if (doc.isError || !doc.data?.version) {
    return <p className="text-foreground/60">Document unavailable.</p>;
  }

  const version = doc.data.version;
  return (
    <article>
      <h3 className="text-base font-bold">{version.title}</h3>
      <p className="mt-1 text-xs font-semibold text-foreground/50">
        Version {version.version} · {version.locale.toUpperCase()}
        {version.effective_at
          ? ` · effective ${new Date(version.effective_at).toLocaleDateString()}`
          : ''}
      </p>
      <div className="prose-sm mt-3 max-h-80 overflow-y-auto whitespace-pre-wrap text-sm text-foreground/80">
        {version.body}
      </div>
    </article>
  );
}

export function LegalPage() {
  const { user } = useSession();
  const [locale, setLocale] = useState<'en' | 'fr'>('en');
  const [accepted, setAccepted] = useState(false);

  const documents = useQuery({
    queryKey: ['legal-documents'],
    queryFn: getLegalDocuments,
  });
  const versions = useQuery({
    queryKey: ['legal-versions', locale],
    queryFn: async () => {
      const list = await getLegalDocuments();
      const details = await Promise.all(
        list.results.map((d) => getLegalDocument(d.slug, locale)),
      );
      return details;
    },
    enabled: documents.isSuccess,
  });

  const accept = useMutation({
    mutationFn: () =>
      acceptLegalDocuments(
        (versions.data ?? [])
          .map((d) => d.version?.id)
          .filter((id): id is string => Boolean(id)),
      ),
    onSuccess: () => setAccepted(true),
  });

  return (
    <div>
      <PageHeader
        title="Legal"
        description="Terms, privacy, and program rules."
      />
      <div className="mb-4 flex items-center gap-2">
        <span className="text-sm font-semibold text-foreground/70">Language:</span>
        {(['en', 'fr'] as const).map((l) => (
          <button
            key={l}
            type="button"
            onClick={() => setLocale(l)}
            className={`rounded-md px-3 py-1.5 text-sm font-bold transition-colors ${
              locale === l ? 'bg-primary text-white' : 'bg-primary-soft/60 text-foreground/80'
            }`}
          >
            {l === 'en' ? 'English' : 'Français'}
          </button>
        ))}
      </div>

      <div className="flex flex-col gap-4">
        {documents.isPending && <p className="text-foreground/70">Loading documents…</p>}
        {documents.data?.results.map((doc) => (
          <GlassPanel key={doc.id}>
            <LegalDocumentCard slug={doc.slug} locale={locale} />
          </GlassPanel>
        ))}
      </div>

      {user && (
        <div className="mt-6">
          <GlassPanel>
            <h2 className="text-base font-bold">Acceptance</h2>
            <p className="mt-1 text-sm text-foreground/70">
              Record your acceptance of the current document versions.
            </p>
            <button
              type="button"
              onClick={() => accept.mutate()}
              disabled={accept.isPending || accepted || !versions.data?.length}
              className="mt-3 rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
            >
              {accepted ? 'Accepted' : accept.isPending ? 'Recording…' : 'Accept all documents'}
            </button>
            {accept.isError && (
              <p role="alert" className="mt-2 text-sm font-semibold text-danger">
                {accept.error instanceof Error ? accept.error.message : 'Failed.'}
              </p>
            )}
          </GlassPanel>
        </div>
      )}
    </div>
  );
}
