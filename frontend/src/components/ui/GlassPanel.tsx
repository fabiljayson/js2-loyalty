import type { HTMLAttributes } from 'react';

import { cn } from '../../lib/utils';

type GlassPanelProps = HTMLAttributes<HTMLDivElement>;

export function GlassPanel({ className, ...props }: GlassPanelProps) {
  return <div className={cn('glass rounded-lg p-6', className)} {...props} />;
}
