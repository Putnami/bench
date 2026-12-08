import type { ReactNode } from 'react';
import { ErrorBoundary } from 'waku/router/client';

// The root element sets `lang="en"`. It keeps Waku's default root (charset, viewport, error boundary).
export default async function RootElement({ children }: { children: ReactNode }) {
  return (
    <ErrorBoundary>
      <html lang="en">
        <head>
          <meta charSet="utf-8" />
          <meta name="viewport" content="width=device-width, initial-scale=1" />
        </head>
        <body>{children}</body>
      </html>
    </ErrorBoundary>
  );
}

export const getConfig = async () => {
  return {
    render: 'dynamic',
  } as const;
};
