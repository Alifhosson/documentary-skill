import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(92);
Config.setConcurrency(2); // safe for 8 GB RAM laptops; raise to 4 on stronger PCs
Config.setOverwriteOutput(true);
