import QtQuick
import qs.Commons

// One limit on the weekly card, in the colour of its gauge.
Column {
  id: column
  required property var bar
  property var gauge: ({ known: false })
  property string name: ""
  readonly property color ink: bar.gaugeInk(gauge)
  width: (parent.width - 32) / 3
  spacing: 4

  HudLabel { text: parent.name; color: parent.ink }
  Row {
    spacing: 5
    Text {
      text: column.gauge.known ? Math.round(column.gauge.used * 100) + " %" : "—"
      color: column.ink
      font.family: Style.fontFamily
      font.pixelSize: 15
      font.bold: true
    }
    Text {
      visible: column.gauge.projected === true
      text: column.gauge.daily === false ? "≈" : "→"
      color: bar.dim
      font.pixelSize: 15
    }
    Text {
      visible: column.gauge.projected === true
      text: visible ? Math.round(column.gauge.forecast * 100) + " %" : ""
      color: visible ? bar.forecastInk(column.gauge) : bar.dim
      font.family: Style.fontFamily
      font.pixelSize: 15
      font.bold: true
    }
  }
  HudLabel {
    visible: parent.gauge.known && parent.gauge.reset > 0
    text: visible ? "RESET " + bar.clockText(parent.gauge.reset) : ""
    color: bar.bright
    font.bold: false
  }
  Repeater {
    model: bar.gaugeRows(parent.gauge)
    delegate: Row {
      required property var modelData
      spacing: 6
      HudLabel { width: 40; text: modelData.k; color: bar.dim }
      HudLabel { text: modelData.v; color: bar.bright; font.bold: false }
    }
  }
}
