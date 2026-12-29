import QtQuick

// Weekly limits, in the rail's order: the first on top.
Row {
  id: limitsCard
  required property var bar
  spacing: 16

  GaugeColumn { bar: limitsCard.bar; name: "GROK"; gauge: bar.gauges[1] || ({ known: false }) }
  GaugeColumn { bar: limitsCard.bar; name: "CHATGPT"; gauge: bar.gauges[0] || ({ known: false }) }
}
