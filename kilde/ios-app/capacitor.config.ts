import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'no.andha.coach',
  appName: 'Coach',
  webDir: 'www',
  backgroundColor: '#120e0b',
  ios: { contentInset: 'never', backgroundColor: '#120e0b' },
  plugins: { PushNotifications: { presentationOptions: ['badge', 'sound', 'alert'] } }
};

export default config;
