import { useEffect, useState } from 'react';

type Versions = Record<'taap-core' | 'taap-ui' | 'receptor', string | null>;

function validVersion(value: unknown): value is string | null {
  return value === null || typeof value === 'string';
}

export function useTaapVersions() {
  const [versions, setVersions] = useState<Versions>();
  const [error, setError] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    void fetch('/api/v2/taap_versions/', { credentials: 'same-origin', signal: controller.signal })
      .then(async (response) => {
        if (!response.ok) throw new Error(`Version request failed: ${response.status}`);
        const data: unknown = await response.json();
        if (!data || typeof data !== 'object' ||
          !('taap-core' in data) || !('taap-ui' in data) || !('receptor' in data) ||
          !validVersion(data['taap-core']) || !validVersion(data['taap-ui']) || !validVersion(data.receptor)) {
          throw new Error('Invalid RPM version response');
        }
        setVersions({ 'taap-core': data['taap-core'], 'taap-ui': data['taap-ui'], receptor: data.receptor });
      })
      .catch(() => {
        if (!controller.signal.aborted) setError(true);
      });
    return () => controller.abort();
  }, []);

  return { versions, error };
}
