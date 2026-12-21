export async function requestNotificationOrganizations<T>(
  request: (url: string) => Promise<T>,
  originalUrl: string,
  fallbackUrl: string
): Promise<T> {
  try {
    return await request(originalUrl);
  } catch (error) {
    if (
      typeof error !== 'object' ||
      error === null ||
      !('statusCode' in error) ||
      error.statusCode !== 400 ||
      !('body' in error) ||
      typeof error.body !== 'object' ||
      error.body === null ||
      !('detail' in error.body) ||
      error.body.detail !==
        'The permission notification_admin_role is not valid for model organization'
    ) {
      throw error;
    }
    return request(fallbackUrl);
  }
}
