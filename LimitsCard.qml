import QtQuick
import qs.Commons
import "Model.js" as Model

// Weekly limits, in the rail's order, then the tokens of both, stacked:
// ChatGPT from the bottom, Grok on top of it.
Column {
  id: limitsCard
  required property var bar
  readonly property color codexInk: bar.gaugeInk({key:"codex"})
  readonly property color claudeInk: bar.gaugeInk({key:"claude"})
  readonly property color grokInk: bar.gaugeInk({key:"grok"})
  width: parent.width
  spacing: 6

  Row {
    width: parent.width
    spacing: 16
    GaugeColumn { bar: limitsCard.bar; name: "GROK"; gauge: bar.gauges[1] || ({ known: false }) }
    GaugeColumn { bar: limitsCard.bar; name: "CLAUDE"; gauge: bar.gauges[2] || ({ known: false }) }
    GaugeColumn { bar: limitsCard.bar; name: "CHATGPT"; gauge: bar.gauges[0] || ({ known: false }) }
  }

  Column {
    id: graphs
    readonly property var bars: Model.historyBars(limitsCard.bar.aiDays, 90, limitsCard.bar.now.getTime())
    readonly property var week: bars.slice(-7)
    readonly property real peak: Math.max(1, bars.reduce(function(m, b) { return Math.max(m, b.tokens) }, 0))
    readonly property real weekPeak: Math.max(1, week.reduce(function(m, b) { return Math.max(m, b.tokens) }, 0))
    readonly property real total: bars.reduce(function(sum, b) { return sum + b.tokens }, 0)
    width: parent.width
    spacing: 4

    HudSection { ink: limitsCard.bar.hud; noteInk: limitsCard.bar.dim; title: "90 DAYS"; note: "total " + Model.tokenText(graphs.total) }
    Item {
      id: historyPlot
      width: parent.width
      height: 48
      Repeater {
        model: graphs.bars
        delegate: Item {
          id: dayBar
          required property var modelData
          required property int index
          readonly property real slot: historyPlot.width / 90
          readonly property real grokHeight: modelData.grok > 0 ? Math.max(1, height * modelData.grok / graphs.peak) : 0
          x: index * slot
          width: Math.max(1, slot - 1)
          height: historyPlot.height
          Rectangle {
            anchors.bottom: parent.bottom
            width: parent.width
            height: dayBar.modelData.tokens > 0 ? Math.max(2, parent.height * dayBar.modelData.tokens / graphs.peak) : 1
            color: dayBar.modelData.tokens > 0 ? limitsCard.codexInk : Qt.alpha(Color.foreground, 0.1)
            Rectangle {
              width: parent.width
              height: dayBar.grokHeight + dayBar.height * dayBar.modelData.claude / graphs.peak
              color: limitsCard.claudeInk
            }
            Rectangle {
              width: parent.width
              height: dayBar.grokHeight
              color: limitsCard.grokInk
            }
          }
        }
      }
    }

    HudSection { ink: limitsCard.bar.hud; noteInk: limitsCard.bar.dim; title: "TOKENS BY DAY" }
    Repeater {
      model: graphs.week
      delegate: Item {
        id: dayRow
        required property var modelData
        width: graphs.width
        height: 16
        HudLabel {
          width: 44
          anchors.verticalCenter: parent.verticalCenter
          text: limitsCard.bar.weekDays[new Date(dayRow.modelData.date + "T12:00:00").getDay()]
          color: dayRow.modelData.today ? limitsCard.bar.bright : limitsCard.bar.dim
        }
        Rectangle {
          x: 48
          anchors.verticalCenter: parent.verticalCenter
          width: parent.width - 48 - 52
          height: 6
          color: Qt.alpha(Color.foreground, 0.1)
          Row {
            height: parent.height
            Rectangle {
              width: dayRow.width > 100 ? (dayRow.width - 100) * dayRow.modelData.codex / graphs.weekPeak : 0
              height: parent.height
              color: limitsCard.codexInk
            }
            Rectangle {
              width: Math.max(0, dayRow.width - 100) * dayRow.modelData.claude / graphs.weekPeak
              height: parent.height
              color: limitsCard.claudeInk
            }
            Rectangle {
              width: dayRow.modelData.grok > 0 ? Math.max(1, (dayRow.width - 100) * dayRow.modelData.grok / graphs.weekPeak) : 0
              height: parent.height
              color: limitsCard.grokInk
            }
          }
        }
        HudLabel {
          anchors.right: parent.right
          anchors.verticalCenter: parent.verticalCenter
          text: Model.tokenText(dayRow.modelData.tokens)
          color: limitsCard.bar.bright
          font.bold: false
        }
      }
    }
    Row {
      spacing: 14
      Repeater {
        model: [{ name: "CHATGPT", ink: limitsCard.codexInk }, { name: "CLAUDE", ink: limitsCard.claudeInk }, { name: "GROK", ink: limitsCard.grokInk }]
        delegate: Row {
          required property var modelData
          spacing: 5
          Rectangle { width: 6; height: 6; anchors.verticalCenter: parent.verticalCenter; color: parent.modelData.ink }
          HudLabel { text: parent.modelData.name; color: parent.modelData.ink; font.bold: false }
        }
      }
    }
  }
}
