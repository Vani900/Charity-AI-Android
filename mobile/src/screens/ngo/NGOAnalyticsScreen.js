/**
 * NGO Analytics Screen.
 */

import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, ActivityIndicator } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { ngosAPI } from '../../services/api';
import { Colors, Typography, Spacing, BorderRadius, Shadows, DonationTypeIcons } from '../../utils/theme';

export default function NGOAnalyticsScreen() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    ngosAPI.getAnalytics().then(({ data }) => setAnalytics(data)).catch(() => {}).finally(() => setLoading(false));
  }, []);

  if (loading) return <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center' }}><ActivityIndicator size="large" color={Colors.primary} /></View>;

  const byResource = analytics?.donations_by_resource || {};
  const byStatus = analytics?.donations_by_status || {};
  const total = analytics?.total_donations || 0;

  return (
    <ScrollView style={styles.container}>
      <LinearGradient colors={[Colors.primaryDark, Colors.primary]} style={styles.header}>
        <Text style={styles.headerTitle}>NGO Analytics 📊</Text>
        <Text style={styles.headerSub}>Track your impact and performance</Text>
      </LinearGradient>

      <View style={styles.content}>
        {/* Summary Cards */}
        <View style={styles.summaryRow}>
          {[
            { label: 'Total Donations', value: total, icon: '📦', color: Colors.primary },
            { label: 'People Helped', value: analytics?.people_helped || 0, icon: '🤝', color: Colors.success },
          ].map((s, i) => (
            <View key={i} style={[styles.summaryCard, { borderTopColor: s.color, borderTopWidth: 3 }]}>
              <Text style={styles.summaryIcon}>{s.icon}</Text>
              <Text style={[styles.summaryValue, { color: s.color }]}>{s.value}</Text>
              <Text style={styles.summaryLabel}>{s.label}</Text>
            </View>
          ))}
        </View>

        {/* By Resource */}
        {Object.keys(byResource).length > 0 && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Donations by Resource</Text>
            {Object.entries(byResource).map(([res, count]) => {
              const pct = total > 0 ? (count / total) * 100 : 0;
              return (
                <View key={res} style={styles.resourceRow}>
                  <Text style={styles.resourceEmoji}>{DonationTypeIcons[res]}</Text>
                  <View style={styles.resourceInfo}>
                    <View style={styles.resourceTop}>
                      <Text style={styles.resourceLabel}>{res}</Text>
                      <Text style={styles.resourceCount}>{count} ({Math.round(pct)}%)</Text>
                    </View>
                    <View style={styles.bar}><View style={[styles.barFill, { width: `${pct}%`, backgroundColor: Colors.primary }]} /></View>
                  </View>
                </View>
              );
            })}
          </View>
        )}

        {/* By Status */}
        {Object.keys(byStatus).length > 0 && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Donations by Status</Text>
            <View style={styles.statusGrid}>
              {Object.entries(byStatus).map(([status, count]) => (
                <View key={status} style={styles.statusCard}>
                  <Text style={styles.statusCount}>{count}</Text>
                  <Text style={styles.statusLabel}>{status.replace('_', ' ')}</Text>
                </View>
              ))}
            </View>
          </View>
        )}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: Colors.background },
  header: { paddingTop: 60, paddingBottom: 30, paddingHorizontal: Spacing.xl },
  headerTitle: { fontSize: Typography.fontSize.xl, fontWeight: '800', color: '#FFF' },
  headerSub: { color: 'rgba(255,255,255,0.8)', marginTop: 4 },
  content: { padding: Spacing.lg },
  summaryRow: { flexDirection: 'row', gap: Spacing.md, marginBottom: Spacing.lg },
  summaryCard: { flex: 1, backgroundColor: Colors.surface, borderRadius: BorderRadius.lg, padding: Spacing.lg, alignItems: 'center', ...Shadows.sm },
  summaryIcon: { fontSize: 32, marginBottom: Spacing.sm },
  summaryValue: { fontSize: Typography.fontSize['2xl'], fontWeight: '800' },
  summaryLabel: { fontSize: Typography.fontSize.sm, color: Colors.textSecondary, textAlign: 'center', marginTop: 4 },
  section: { backgroundColor: Colors.surface, borderRadius: BorderRadius.xl, padding: Spacing.lg, marginBottom: Spacing.lg, ...Shadows.sm },
  sectionTitle: { fontSize: Typography.fontSize.lg, fontWeight: '700', color: Colors.text, marginBottom: Spacing.md },
  resourceRow: { flexDirection: 'row', alignItems: 'center', gap: Spacing.md, marginBottom: Spacing.md },
  resourceEmoji: { fontSize: 28, width: 36 },
  resourceInfo: { flex: 1 },
  resourceTop: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 6 },
  resourceLabel: { fontWeight: '600', color: Colors.text, textTransform: 'capitalize' },
  resourceCount: { color: Colors.textSecondary, fontSize: Typography.fontSize.sm },
  bar: { height: 8, backgroundColor: Colors.divider, borderRadius: 4 },
  barFill: { height: '100%', borderRadius: 4 },
  statusGrid: { flexDirection: 'row', flexWrap: 'wrap', gap: Spacing.sm },
  statusCard: { flex: 1, minWidth: '28%', backgroundColor: Colors.background, borderRadius: BorderRadius.md, padding: Spacing.sm, alignItems: 'center' },
  statusCount: { fontSize: Typography.fontSize.xl, fontWeight: '800', color: Colors.primary },
  statusLabel: { fontSize: 10, color: Colors.textSecondary, textAlign: 'center', textTransform: 'capitalize', marginTop: 2 },
});
