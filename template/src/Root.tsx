import React from "react";
import { CalculateMetadataFunction, Composition } from "remotion";
import { Documentary, totalFrames } from "./Documentary";
import { Storyboard } from "./types";
import { Thumbnail } from "./Thumbnail";
import storyboardJson from "../public/storyboard.json";

const sb = storyboardJson as unknown as Storyboard;
const fps = sb.meta.fps ?? 30;
const frames = Math.max(30, totalFrames(sb, fps));

// the length always follows the storyboard that is actually rendered (also a shorter one given with --props)
const fit: CalculateMetadataFunction<{ storyboard: Storyboard; vertical?: boolean; draft?: boolean }> = ({ props }) => ({
  durationInFrames: Math.max(30, totalFrames(props.storyboard, fps)),
});

export const RemotionRoot: React.FC = () => (
  <>
    {/* main YouTube video, 16:9 */}
    <Composition
      id="Documentary"
      component={Documentary}
      durationInFrames={frames}
      fps={fps}
      width={1920}
      height={1080}
      defaultProps={{ storyboard: sb, vertical: false }}
      calculateMetadata={fit}
    />
    {/* Shorts / Reels cut, 9:16, same storyboard */}
    <Composition
      id="DocumentaryShort"
      component={Documentary}
      durationInFrames={frames}
      fps={fps}
      width={1080}
      height={1920}
      defaultProps={{ storyboard: sb, vertical: true }}
      calculateMetadata={fit}
    />
    {/* YouTube thumbnail 1280x720: npx remotion still Thumbnail out/thumbnail.png */}
    <Composition id="Thumbnail" component={Thumbnail} durationInFrames={1} fps={fps} width={1280} height={720} defaultProps={{ storyboard: sb }} />
  </>
);
