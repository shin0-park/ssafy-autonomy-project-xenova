import { render, screen } from '@testing-library/react';
import { createMemoryRouter, RouterProvider } from 'react-router';
import { describe, expect, it, vi } from 'vitest';
import { ApiError } from '../api/client';
import { VmDetailPage } from './VmDetailPage';

const vmQuery = vi.hoisted(() => ({ value: {} as Record<string, unknown> }));

vi.mock('../api/queries', () => ({
  useVm: () => vmQuery.value,
  useEvents: () => ({ data: undefined, error: null, isPending: true }),
}));
vi.mock('../layout/DriveContext', () => ({
  useDrive: () => ({ drive: null, socket: 'connecting' }),
}));

function renderDetail() {
  const router = createMemoryRouter([{ path: '/dashboard/vms/:vmId', element: <VmDetailPage /> }], {
    initialEntries: ['/dashboard/vms/missing'],
  });
  return render(<RouterProvider router={router} />);
}

describe('VM 상세 부제 (S15P31E110-469)', () => {
  it('조회 중에는 "불러오는 중"', () => {
    vmQuery.value = { data: undefined, error: null, isPending: true };
    renderDetail();
    expect(screen.getByText(/VM 정보를 불러오는 중입니다\./)).toBeInTheDocument();
  });

  it('조회가 실패하면 "불러오는 중"이 남지 않고 "불러오지 못했습니다"', () => {
    vmQuery.value = {
      data: undefined,
      error: new ApiError(404, { code: 'VM_NOT_FOUND', message: '존재하지 않는 VM입니다.' }),
      isPending: false,
    };
    renderDetail();
    expect(screen.getByText(/VM 정보를 불러오지 못했습니다\./)).toBeInTheDocument();
    expect(screen.queryByText(/불러오는 중/)).toBeNull();
  });
});
