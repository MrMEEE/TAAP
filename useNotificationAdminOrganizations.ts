import { useCallback, useMemo } from 'react';
import useSWR from 'swr';
import { useGetRequest } from '../../common/crud/useGet';
import { Organization } from '../interfaces/Organization';
import { AwxItemsResponse } from './AwxItemsResponse';
import { awxAPI } from './api/awx-utils';
import { requestNotificationOrganizations } from './notificationPermission';

export function useNotificationAdminOrganizations() {
  const request = useGetRequest<AwxItemsResponse<Organization>>();
  const url = awxAPI`/organizations/?role_level=notification_admin_role`;
  const fallbackUrl = awxAPI`/organizations/?role_level=add_notificationtemplate`;
  const response = useSWR(
    url,
    (originalUrl: string) => requestNotificationOrganizations(request, originalUrl, fallbackUrl),
    { dedupingInterval: 0 }
  );
  const refresh = useCallback(() => void response.mutate(), [response]);
  let error = response.error as Error;
  if (error && !(error instanceof Error)) {
    error = new Error('Unknown error');
  }
  return useMemo(
    () => ({
      data: response.data,
      error: response.isLoading ? undefined : error,
      refresh,
      isLoading: response.isLoading,
    }),
    [response.data, response.isLoading, error, refresh]
  );
}
