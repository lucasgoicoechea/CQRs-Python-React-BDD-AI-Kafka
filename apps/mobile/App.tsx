import { useMemo, useState } from "react";
import {
  ActivityIndicator,
  Pressable,
  SafeAreaView,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import { StatusBar } from "expo-status-bar";

import { demoOrderId } from "./src/data/demoJourney";
import { createOrderJourneyApi, type JourneyResult } from "./src/data/orderJourneyApi";
import { OrderJourneyCard } from "./src/ui/OrderJourneyCard";
import { colors } from "./src/ui/theme";

export default function App() {
  const api = useMemo(() => createOrderJourneyApi(), []);
  const [orderId, setOrderId] = useState(demoOrderId);
  const [result, setResult] = useState<JourneyResult>();
  const [error, setError] = useState<string>();
  const [loading, setLoading] = useState(false);

  const lookup = async () => {
    setLoading(true);
    setError(undefined);

    try {
      setResult(await api.getJourney(orderId));
    } catch (cause) {
      setResult(undefined);
      setError(cause instanceof Error ? cause.message : "Unable to load this order.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.safeArea}>
      <StatusBar style="dark" />
      <ScrollView contentContainerStyle={styles.screen}>
        <Text style={styles.kicker}>CUSTOMER COMPANION</Text>
        <Text style={styles.heading}>Track your order.</Text>
        <Text style={styles.intro}>A clear, read-only view of every milestone from checkout to delivery.</Text>

        <View style={styles.search}>
          <TextInput
            accessibilityLabel="Order ID"
            autoCapitalize="characters"
            onChangeText={setOrderId}
            placeholder="ORD-2026-0042"
            placeholderTextColor={colors.muted}
            style={styles.input}
            value={orderId}
          />
          <Pressable accessibilityRole="button" onPress={lookup} style={styles.button}>
            <Text style={styles.buttonText}>Track</Text>
          </Pressable>
        </View>

        {loading ? <ActivityIndicator color={colors.brand} style={styles.feedback} /> : null}
        {error ? <Text style={[styles.feedback, styles.error]}>{error}</Text> : null}

        {result ? (
          <>
            {result.source === "demo" ? (
              <View style={styles.notification}>
                <Text style={styles.notificationTitle}>Demo notification · Order shipped</Text>
                <Text style={styles.notificationBody}>Your package is moving. Timeline refreshed automatically.</Text>
              </View>
            ) : null}
            <OrderJourneyCard journey={result.journey} />
          </>
        ) : (
          <View style={styles.empty}>
            <Text style={styles.emptyTitle}>Try the portfolio demo</Text>
            <Text style={styles.emptyBody}>Use {demoOrderId} to preview a complete customer journey.</Text>
          </View>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: { backgroundColor: colors.background, flex: 1 },
  screen: { flexGrow: 1, padding: 22, paddingTop: 48 },
  kicker: { color: colors.brand, fontSize: 11, fontWeight: "800", letterSpacing: 1.7 },
  heading: { color: colors.ink, fontSize: 36, fontWeight: "900", letterSpacing: -1, marginTop: 10 },
  intro: { color: colors.muted, fontSize: 15, lineHeight: 22, marginTop: 8, maxWidth: 340 },
  search: { flexDirection: "row", gap: 10, marginBottom: 18, marginTop: 26 },
  input: { backgroundColor: colors.surface, borderColor: colors.line, borderRadius: 14, borderWidth: 1, color: colors.ink, flex: 1, fontSize: 14, fontWeight: "600", paddingHorizontal: 14 },
  button: { backgroundColor: colors.brand, borderRadius: 14, justifyContent: "center", paddingHorizontal: 20, paddingVertical: 15 },
  buttonText: { color: "#FFFFFF", fontSize: 14, fontWeight: "800" },
  feedback: { marginBottom: 18 },
  error: { color: "#B42318", fontSize: 13, fontWeight: "600" },
  notification: { backgroundColor: colors.warningSoft, borderRadius: 14, marginBottom: 14, padding: 14 },
  notificationTitle: { color: colors.warning, fontSize: 13, fontWeight: "800" },
  notificationBody: { color: colors.warning, fontSize: 12, lineHeight: 17, marginTop: 3 },
  empty: { backgroundColor: colors.brandSoft, borderRadius: 18, padding: 20 },
  emptyTitle: { color: colors.ink, fontSize: 17, fontWeight: "800" },
  emptyBody: { color: colors.muted, fontSize: 13, lineHeight: 19, marginTop: 6 },
});
