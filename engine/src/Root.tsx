import React from "react";
import { Composition } from "remotion";
import defaultDna from "./default_dna.json";
import { ActiveEpisode, type ActiveEpisodeProps } from "./episodes/ActiveEpisode";
import { MotionStudioEpisode, type MotionStudioProps } from "./episodes/MotionStudioEpisode";
import { FactoryComposition } from "./FactoryComposition";
import type { FactoryProps, StyleDNA } from "./types";

const DEFAULT_STUDIO_PROPS: MotionStudioProps = {
  styleId: "tactile_editorial",
  lang: "si",
  fps: 30,
  totalDurationSec: 52,
  shots: [
    { id: "s01", act: 0, type: "sticker_hook", mode: "light", duration_s: 26, badge: "GIGNILO STUDIO", headline: "ZERO AI SLOP" },
    { id: "s02", act: 5, type: "brand_outro", mode: "dark", duration_s: 26, outro_handle: "@GigniloBot • Link in Bio" },
  ],
  words: [],
  footer: "Pay & eligibility vary • Never pay to apply",
};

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

const DEFAULT_FACTORY_PROPS: FactoryProps = {
  lang: "si",
  regionCode: "LK",
  fps: 30,
  totalDurationSec: 10,
  footer: "Pay & eligibility vary • Never pay to apply",
  dna: defaultDna as StyleDNA,
  scenes: [],
  words: [],
};

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="MotionStudio"
      component={MotionStudioEpisode}
      durationInFrames={52 * 30}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={DEFAULT_STUDIO_PROPS}
      calculateMetadata={({ props }) => {
        const fps = props.fps || 30;
        const dur = Math.max(8, Math.min(96, Number(props.totalDurationSec || 52)));
        return { durationInFrames: Math.round(dur * fps), fps, width: 1080, height: 1920 };
      }}
    />
    <Composition
      id="ActiveEpisode"
      component={ActiveEpisode}
      durationInFrames={54 * 30}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={DEFAULT_ACTIVE_PROPS}
      calculateMetadata={({ props }) => {
        const fps = props.fps || 30;
        const dur = Math.max(8, Math.min(96, Number(props.totalDurationSec || 54)));
        return { durationInFrames: Math.round(dur * fps), fps, width: 1080, height: 1920 };
      }}
    />
    <Composition
      id="Factory"
      component={FactoryComposition}
      durationInFrames={10 * 30}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={DEFAULT_FACTORY_PROPS}
      calculateMetadata={({ props }) => {
        const fps = props.fps || 30;
        const dur = Math.max(6, Math.min(96, Number(props.totalDurationSec || 10)));
        return { durationInFrames: Math.round(dur * fps), fps, width: 1080, height: 1920 };
      }}
    />
  </>
);
