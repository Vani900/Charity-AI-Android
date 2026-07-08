/**
 * Emergency Redux slice.
 */

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { emergencyAPI } from '../../services/api';

export const fetchEmergencyAlerts = createAsyncThunk(
  'emergency/fetchAlerts',
  async ({ lat, lng, radius = 30 }) => {
    const { data } = await emergencyAPI.getAlerts(lat, lng, radius);
    return data;
  }
);

const emergencySlice = createSlice({
  name: 'emergency',
  initialState: { alerts: [], types: [], hasActiveAlerts: false, isLoading: false },
  reducers: {
    clearAlerts: (s) => { s.alerts = []; s.hasActiveAlerts = false; },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchEmergencyAlerts.pending, (s) => { s.isLoading = true; })
      .addCase(fetchEmergencyAlerts.fulfilled, (s, a) => {
        s.isLoading = false;
        s.alerts = a.payload.alerts || [];
        s.types = a.payload.emergency_types || [];
        s.hasActiveAlerts = (a.payload.alerts?.length || 0) > 0;
      })
      .addCase(fetchEmergencyAlerts.rejected, (s) => { s.isLoading = false; });
  },
});

export const { clearAlerts } = emergencySlice.actions;
export default emergencySlice.reducer;
