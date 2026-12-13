import React from "react";
import { Composition } from "remotion";
import defaultDna from "./default_dna.json";
import { ActiveEpisode, type ActiveEpisodeProps } from "./episodes/ActiveEpisode";
import { DynamicMotionEpisode, type DynamicMotionEpisodeProps } from "./episodes/DynamicMotionEpisode";
import { FactoryComposition } from "./FactoryComposition";
import type { FactoryProps, StyleDNA } from "./types";

const DEFAULT_ACTIVE_PROPS: ActiveEpisodeProps = {
  styleId: "tactile_editorial",
  lang: "si",
  fps: 30,
  totalDurationSec: 54,
  words: [],
  beatBounds: [0, 6.5, 15.5, 24.0, 33.5, 43.0, 53.5],
  media: {},
  footer: "Pay & eligibility vary • Never pay to apply",
};

const DEFAULT_DYNAMIC_PROPS: DynamicMotionEpisodeProps = {
  styleId: "tactile_editorial",
  lang: "si",
  fps: 30,
  totalDurationSec: 54,
  words: [],
  beatBounds: [0, 6.5, 15.5, 24.0, 33.5, 43.0, 53.5],
  media: {},
  footer: "Pay & eligibility vary • Never pay to apply",
  cuts: [],
};

const DEFAULT_FACTORY_PROPS: FactoryProps = {
  lang: "si",
  regionCode: "LK",
  fps: 30,
  totalDurationSec: 10,
  footer: "Pay & eligibility vary • Never pay to apply",
  dna: defaultDna as unknown as StyleDNA,
  scenes: [
    { id: "s1", layout: "L3", mode: "dark", duration_s: 5, badge: "PHASE A", headline: "Zero AI Slop Engine" },
    { id: "s2", layout: "L4", mode: "dark", duration_s: 5, card: { kind: "end_card", bot_handle: "@GigniloBot", channels_line: "Telegram + WhatsApp", cta_benefit: "Free Scam Check" } },
  ],
  words: [],
};

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="ActiveEpisode"
      component={ActiveEpisode as unknown as React.FC<Record<string, unknown>>}
      durationInFrames={54 * 30}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={DEFAULT_ACTIVE_PROPS as unknown as Record<string, unknown>}
      calculateMetadata={({ props }) => {
        const p = props as unknown as Partial<ActiveEpisodeProps>;
        const fps = Number(p.fps || 30);
        const dur = Math.max(8, Math.min(95, Number(p.totalDurationSec || 54)));
        return { durationInFrames: Math.round(dur * fps), fps, width: 1080, height: 1920 };
      }}
    />
    <Composition
      id="DynamicMotionEpisode"
      component={DynamicMotionEpisode as unknown as React.FC<Record<string, unknown>>}
      durationInFrames={54 * 30}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={DEFAULT_DYNAMIC_PROPS as unknown as Record<string, unknown>}
      calculateMetadata={({ props }) => {
        const p = props as unknown as Partial<DynamicMotionEpisodeProps>;
        const fps = Number(p.fps || 30);
        const dur = Math.max(8, Math.min(95, Number(p.totalDurationSec || 54)));
        return { durationInFrames: Math.round(dur * fps), fps, width: 1080, height: 1920 };
      }}
    />
    <Composition
      id="Factory"
      component={FactoryComposition as unknown as React.FC<Record<string, unknown>>}
      durationInFrames={10 * 30}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={DEFAULT_FACTORY_PROPS as unknown as Record<string, unknown>}
      calculateMetadata={({ props }) => {
        const p = props as unknown as Partial<FactoryProps>;
        const fps = Number(p.fps || 30);
        const dur = Math.max(6, Math.min(95, Number(p.totalDurationSec || 10)));
        return { durationInFrames: Math.round(dur * fps), fps, width: 1080, height: 1920 };
      }}
    />
  </>
);
