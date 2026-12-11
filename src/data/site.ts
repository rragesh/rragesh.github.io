export const BASE = "https://rragesh.github.io/";
export const LINKEDIN = "https://www.linkedin.com/in/ragesh-ramachandran/";
export const MEDIUM = "https://rragesh.medium.com/";
export const GITHUB = "https://github.com/EnigmaRagesh";
export const ROBOTAIR_URL = "https://robotair.io/";
export const WRITING = "/writing/";
export const STAY_IN_TOUCH = `${WRITING}#stay-in-touch`;
export const ROSCON_INDIA_2023 = "/talks/roscon-india-2023/";
export const ROS_INDUSTRIAL_2022 = "/talks/ros-industrial-2022-manipulation-workshop/";
export const PERSON_ID = `${BASE}#ragesh`;
export const ROBOTAIR_ID = `${BASE}#robotair`;
export const GOOGLE_SITE_VERIFICATION = "K6vXoyADUXSxY4u8uVKJPiKUSXMnxKISFHwJyM7cCKU";

export type NavKey = "home" | "story" | "work" | "writing" | "approach";

export const NAVIGATION: ReadonlyArray<{ key: NavKey; href: string; label: string }> = [
  { key: "home", href: "/", label: "Home" },
  { key: "story", href: "/about.html", label: "My story" },
  { key: "work", href: "/work.html", label: "Work" },
  { key: "approach", href: "/how-i-work.html", label: "How I work" },
  { key: "writing", href: WRITING, label: "Writing" },
];

export function articlePath(id: string): string {
  return `${WRITING}${id}/`;
}

/** Canonical Person entity embedded in <head> across the site for Knowledge Graph discovery. */
export const PERSON_SCHEMA = {
  "@type": "Person",
  "@id": PERSON_ID,
  name: "Ragesh Ramachandran",
  givenName: "Ragesh",
  familyName: "Ramachandran",
  jobTitle: "Robotics Engineer & Founder",
  url: BASE,
  image: `${BASE}img/optimized/ragesh-roscon-2023.webp`,
  mainEntityOfPage: { "@id": `${BASE}#profile` },
  affiliation: { "@id": ROBOTAIR_ID },
  description:
    "Robotics engineer and founder with 10+ years of experience spanning planetary rovers, ROS and ROS 2 middleware, autonomous robot fleets, and software-factory infrastructure for defense robotics. Founder of Robotair, with deployment leadership at NODE Robotics and robotics research at Fraunhofer IPA and ROS-Industrial.",
  knowsAbout: [
    "Robotics DevOps",
    "Physical AI deployment",
    "Robot fleet operations",
    "ROS",
    "ROS 2",
    "Robotics middleware",
    "Autonomous mobile robots",
    "Automated guided vehicles",
    "Defense robotics software infrastructure",
    "CI/CD",
    "OTA updates",
    "Robot observability",
    "Incident response",
    "On-premise and cloud infrastructure",
    "Ansible",
    "GitLab CI/CD",
  ],
  sameAs: [LINKEDIN, MEDIUM, GITHUB],
} as const;

/** Canonical Organization entity for Robotair, linked with Ragesh as founder. */
export const ROBOTAIR_SCHEMA = {
  "@type": "Organization",
  "@id": ROBOTAIR_ID,
  name: "Robotair",
  url: ROBOTAIR_URL,
  founder: { "@id": PERSON_ID },
  description:
    "A robotics DevOps infrastructure layer for application packaging, over-the-air updates, and monitoring.",
} as const;

/** Absolute URL for a site path: "/" → BASE, "/about.html" → BASE + "about.html". */
export function absolute(path: string, site: URL | string = BASE): string {
  return new URL(path, site).href;
}
