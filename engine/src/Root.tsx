import React from "react";
import { Composition } from "remotion";
import defaultDna from "./default_dna.json";
import { FactoryComposition } from "./FactoryComposition";
import type { FactoryProps, StyleDNA } from "./types";

const DEFAULT_PROPS: FactoryProps = {
  lang: "si",
  regionCode: "LK",
  fps: 30,
  totalDurationSec: 12,
  footer: "Pay & eligibility vary • Never pay to apply",
  dna: defaultDna as StyleDNA,
  scenes: [
    { id: "s1", type: "mm-2d-art-feature", mode: "dark", art_id: "subsea_cable", duration_s: 6, kicker: "GIGNILO V5", headline: "Mixed-Media Pro Engine" },
    { id: "s2", type: "mm-search-cta", mode: "dark", duration_s: 6, headline: "Join Free", search_query: "@GigniloBot • Bio Link" },
  ],
  words: [],
};

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Factory"
    component={FactoryComposition}
    durationInFrames={12 * 30}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={DEFAULT_PROPS}
    calculateMetadata={({ props }) => {
      const fps = props.fps || 30;
      const dur = Math.max(6, Math.min(95, Number(props.totalDurationSec || 12)));
      return { durationInFrames: Math.round(dur * fps), fps, width: 1080, height: 1920 };
    }}
  />
);
