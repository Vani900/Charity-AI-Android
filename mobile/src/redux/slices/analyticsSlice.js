/**
 * Analytics Redux slice.
 */

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { analyticsAPI } from '../../services/api';

export const fetchAnalyticsSummary = createAsyncThunk('analytics/summary', async () => {
  const { data } = await analyticsAPI.getSummary();
  return data;
});

export const fetchMonthlyTrend = createAsyncThunk('analytics/trend', async () => {
  const { data } = await analyticsAPI.getMonthlyTrend();
  return data.trend;
});

const analyticsSlice = createSlice({
  name: 'analytics',
  initialState: { summary: null, monthlyTrend: [], isLoading: false },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchAnalyticsSummary.pending, (s) => { s.isLoading = true; })
      .addCase(fetchAnalyticsSummary.fulfilled, (s, a) => { s.isLoading = false; s.summary = a.payload; })
      .addCase(fetchMonthlyTrend.fulfilled, (s, a) => { s.monthlyTrend = a.payload; });
  },
});

export default analyticsSlice.reducer;
