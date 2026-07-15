import React, { useEffect, useState } from 'react';
import * as Dialog from '@radix-ui/react-dialog';

interface SyncProgressModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export function SyncProgressModal({ isOpen, onClose }: SyncProgressModalProps) {
  const [status, setStatus] = useState('Đang khởi tạo...');
  const [percent, setPercent] = useState(0);

  useEffect(() => {
    let interval: number | undefined;

    if (isOpen) {
      // Start polling
      interval = window.setInterval(async () => {
        try {
          const res = await fetch('http://localhost:8000/api/v1/electricity/weather-sync-status');
          if (res.ok) {
            const data = await res.json();
            setStatus(data.status || 'Đang đồng bộ...');
            setPercent(data.percent || 0);

            if (data.status === 'Hoàn thành!' || data.percent === 100) {
              window.clearInterval(interval);
              setTimeout(() => {
                onClose();
              }, 2000); // close automatically after 2 seconds
            }
          }
        } catch (e) {
          console.error("Error polling sync status", e);
        }
      }, 2000);
    } else {
      setPercent(0);
      setStatus('Đang khởi tạo...');
    }

    return () => {
      if (interval) window.clearInterval(interval);
    };
  }, [isOpen, onClose]);

  return (
    <Dialog.Root open={isOpen} onOpenChange={onClose}>
      <Dialog.Portal>
        <Dialog.Overlay className="dialog-overlay" />
        <Dialog.Content className="dialog-content" style={{ maxWidth: 500 }}>
          <Dialog.Title className="dialog-title">Đồng bộ Thời tiết</Dialog.Title>
          <div style={{ marginTop: '20px' }}>
            <p style={{ marginBottom: '10px', fontWeight: 500 }}>{status}</p>
            <div style={{ width: '100%', backgroundColor: '#e2e8f0', borderRadius: '8px', overflow: 'hidden', height: '24px' }}>
              <div 
                style={{
                  width: `${percent}%`,
                  height: '100%',
                  backgroundColor: '#3b82f6',
                  transition: 'width 0.5s ease',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: 'white',
                  fontSize: '12px',
                  fontWeight: 'bold'
                }}
              >
                {percent > 5 ? `${percent}%` : ''}
              </div>
            </div>
            {percent <= 5 && <p style={{ fontSize: '12px', marginTop: '4px', color: '#64748b' }}>{percent}%</p>}
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
