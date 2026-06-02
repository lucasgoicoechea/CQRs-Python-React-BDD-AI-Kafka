import { StyleSheet, Text, View } from "react-native";

import { statusLabel, type OrderJourney } from "../domain/orderJourney";
import { colors } from "./theme";

type Props = {
  journey: OrderJourney;
};

const formatDate = (value: string) =>
  new Intl.DateTimeFormat("en", {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  }).format(new Date(value));

export function OrderJourneyCard({ journey }: Props) {
  return (
    <View style={styles.card}>
      <View style={styles.heading}>
        <View>
          <Text style={styles.eyebrow}>ORDER {journey.orderId}</Text>
          <Text style={styles.title}>{statusLabel[journey.currentStatus]}</Text>
        </View>
        <View style={styles.statusPill}>
          <Text style={styles.statusText}>PROJECTED</Text>
        </View>
      </View>

      <Text style={styles.caption}>Latest update · {formatDate(journey.updatedAt)}</Text>

      <View style={styles.timeline}>
        {journey.timeline.map((milestone, index) => (
          <View key={milestone.id} style={styles.item}>
            <View style={styles.rail}>
              <View style={styles.dot} />
              {index < journey.timeline.length - 1 ? <View style={styles.line} /> : null}
            </View>
            <View style={styles.content}>
              <Text style={styles.itemTitle}>{milestone.title}</Text>
              <Text style={styles.itemDescription}>{milestone.description}</Text>
              <Text style={styles.timestamp}>{formatDate(milestone.occurredAt)}</Text>
            </View>
          </View>
        ))}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: { backgroundColor: colors.surface, borderRadius: 22, padding: 20 },
  heading: { flexDirection: "row", justifyContent: "space-between", gap: 12 },
  eyebrow: { color: colors.muted, fontSize: 11, fontWeight: "700", letterSpacing: 1 },
  title: { color: colors.ink, fontSize: 25, fontWeight: "800", marginTop: 6 },
  statusPill: { alignSelf: "flex-start", backgroundColor: colors.successSoft, borderRadius: 20, paddingHorizontal: 10, paddingVertical: 6 },
  statusText: { color: colors.success, fontSize: 10, fontWeight: "800", letterSpacing: 1 },
  caption: { color: colors.muted, fontSize: 12, marginTop: 8 },
  timeline: { marginTop: 24 },
  item: { flexDirection: "row", minHeight: 96 },
  rail: { alignItems: "center", marginRight: 14, width: 14 },
  dot: { backgroundColor: colors.brand, borderRadius: 10, height: 14, width: 14 },
  line: { backgroundColor: colors.line, flex: 1, marginVertical: 4, width: 2 },
  content: { flex: 1, paddingBottom: 20 },
  itemTitle: { color: colors.ink, fontSize: 15, fontWeight: "700" },
  itemDescription: { color: colors.muted, fontSize: 13, lineHeight: 19, marginTop: 4 },
  timestamp: { color: colors.brand, fontSize: 11, fontWeight: "700", marginTop: 7 },
});
