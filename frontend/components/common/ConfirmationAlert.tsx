/**
 * Reusable confirmation alert component
 */

import { Alert, Button } from '@mui/material';
import { SPACING } from '@/constants/theme';

interface ConfirmationAlertProps {
  message: string;
  severity?: 'error' | 'warning' | 'info' | 'success';
  confirmText?: string;
  cancelText?: string;
  onConfirm: () => void;
  onCancel: () => void;
}

/**
 * Alert component with confirmation actions
 */
export default function ConfirmationAlert({
  message,
  severity = 'warning',
  confirmText = 'Confirm',
  cancelText = 'Cancel',
  onConfirm,
  onCancel,
}: ConfirmationAlertProps) {
  return (
    <Alert
      severity={severity}
      sx={{ mb: SPACING.lg }}
      action={
        <>
          <Button color="inherit" size="small" onClick={onCancel}>
            {cancelText}
          </Button>
          <Button color="error" size="small" onClick={onConfirm}>
            {confirmText}
          </Button>
        </>
      }
    >
      {message}
    </Alert>
  );
}