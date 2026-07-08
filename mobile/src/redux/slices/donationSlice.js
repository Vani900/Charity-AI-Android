/**
 * Donations Redux slice.
 */

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { donationsAPI, matchingAPI } from '../../services/api';

export const fetchDonations = createAsyncThunk(
  'donations/fetchAll',
  async (params, { rejectWithValue }) => {
    try {
      const { data } = await donationsAPI.getAll(params);
      return data;
    } catch (e) {
      return rejectWithValue(e.response?.data?.detail || 'Failed to fetch donations');
    }
  }
);

export const createDonation = createAsyncThunk(
  'donations/create',
  async (donationData, { rejectWithValue }) => {
    try {
      const { data } = await donationsAPI.create(donationData);
      return data;
    } catch (e) {
      return rejectWithValue(e.response?.data?.detail || 'Failed to create donation');
    }
  }
);

export const fetchDonationById = createAsyncThunk(
  'donations/fetchById',
  async (id, { rejectWithValue }) => {
    try {
      const { data } = await donationsAPI.getById(id);
      return data;
    } catch (e) {
      return rejectWithValue(e.response?.data?.detail);
    }
  }
);

export const fetchMatches = createAsyncThunk(
  'donations/fetchMatches',
  async (matchData, { rejectWithValue }) => {
    try {
      const { data } = await matchingAPI.getMatches(matchData);
      return data.matches;
    } catch (e) {
      return rejectWithValue(e.response?.data?.detail);
    }
  }
);

const donationSlice = createSlice({
  name: 'donations',
  initialState: {
    list: [],
    current: null,
    matches: [],
    isLoading: false,
    error: null,
    createSuccess: false,
  },
  reducers: {
    clearDonationError: (s) => { s.error = null; },
    clearCreateSuccess: (s) => { s.createSuccess = false; },
    setCurrentDonation: (s, a) => { s.current = a.payload; },
    updateDonationInList: (s, a) => {
      const idx = s.list.findIndex((d) => d.id === a.payload.id);
      if (idx !== -1) s.list[idx] = a.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchDonations.pending, (s) => { s.isLoading = true; })
      .addCase(fetchDonations.fulfilled, (s, a) => { s.isLoading = false; s.list = a.payload; })
      .addCase(fetchDonations.rejected, (s, a) => { s.isLoading = false; s.error = a.payload; })

      .addCase(createDonation.pending, (s) => { s.isLoading = true; s.createSuccess = false; })
      .addCase(createDonation.fulfilled, (s, a) => {
        s.isLoading = false; s.createSuccess = true;
        s.list.unshift(a.payload);
      })
      .addCase(createDonation.rejected, (s, a) => { s.isLoading = false; s.error = a.payload; })

      .addCase(fetchDonationById.fulfilled, (s, a) => { s.current = a.payload; })

      .addCase(fetchMatches.fulfilled, (s, a) => { s.matches = a.payload; });
  },
});

export const { clearDonationError, clearCreateSuccess, setCurrentDonation, updateDonationInList } =
  donationSlice.actions;
export default donationSlice.reducer;
