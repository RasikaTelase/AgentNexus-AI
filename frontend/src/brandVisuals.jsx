import {
  Car, CreditCard, HeartPulse, Plane, ShoppingBag, Sparkles,
  Utensils, Wallet, Zap,
} from "lucide-react";

const BRAND_PRESETS = [
  {
    match: ["phonepe", "paytm", "gpay", "upi", "payment", "payments", "fintech", "cashback"],
    bg: "linear-gradient(135deg, #6739b7 0%, #4c1d95 100%)",
    dot: "#6739b7",
    icon: Wallet,
  },
  {
    match: ["hdfc", "bank", "banking", "card", "cards", "credit", "loan", "emi", "finance"],
    bg: "linear-gradient(135deg, #1d4ed8 0%, #1e3a8a 100%)",
    dot: "#2563eb",
    icon: CreditCard,
  },
  {
    match: ["swiggy", "zomato", "food", "restaurant", "restaurants", "dining", "meal", "delivery"],
    bg: "linear-gradient(135deg, #fc8019 0%, #ea580c 100%)",
    dot: "#fc8019",
    icon: Utensils,
  },
  {
    match: ["bajaj", "auto", "automotive", "mobility", "vehicle", "vehicles", "car", "cars", "ev", "electric"],
    bg: "linear-gradient(135deg, #059669 0%, #047857 100%)",
    dot: "#10b981",
    icon: Car,
  },
  {
    match: ["flipkart", "meesho", "meshoo", "shopping", "ecommerce", "retail", "deals", "fashion"],
    bg: "linear-gradient(135deg, #f59e0b 0%, #d97706 100%)",
    dot: "#f59e0b",
    icon: ShoppingBag,
  },
  {
    match: ["sugar", "beauty", "skincare", "cosmetics", "makeup", "salon"],
    bg: "linear-gradient(135deg, #ec4899 0%, #be185d 100%)",
    dot: "#ec4899",
    icon: Sparkles,
  },
  {
    match: ["health", "healthcare", "medical", "pharmacy", "wellness"],
    bg: "linear-gradient(135deg, #0d9488 0%, #0f766e 100%)",
    dot: "#14b8a6",
    icon: HeartPulse,
  },
  {
    match: ["travel", "hotel", "flight", "tourism"],
    bg: "linear-gradient(135deg, #0284c7 0%, #0369a1 100%)",
    dot: "#0ea5e9",
    icon: Plane,
  },
];

const AGENT_LOGOS = [
  { match: ["phonepe"], type: "phonepe", background: "#5f259f" },
  { match: ["hdfc"], type: "hdfc", background: "#ffffff" },
  { match: ["swiggy"], type: "swiggy", background: "#fc8019" },
  { match: ["bajaj"], type: "bajaj", background: "#ffffff" },
  { match: ["meesho", "meshoo"], type: "meesho", background: "#ffffff" },
  { match: ["zomato"], type: "zomato", background: "#e23744" },
  { match: ["cardekho", "car dekho"], type: "cardekho", background: "#f15a3b" },
  { match: ["mdh"], type: "mdh", background: "#ffffff" },
  { match: ["sugar"], type: "sugar", background: "#161616" },
];

function findAgentLogo(company = "") {
  const normalized = company.toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
  return AGENT_LOGOS.find(({ match }) =>
    match.some((name) => normalized === name || normalized.includes(name)),
  );
}

function AgentLogo({ type }) {
  if (type === "phonepe") {
    return (
      <svg viewBox="0 0 48 48" className="h-[78%] w-[78%]" aria-hidden="true">
        <circle cx="24" cy="24" r="21" fill="white" />
        <text x="24" y="32" fill="#5f259f" fontSize="23" fontWeight="800" textAnchor="middle">पे</text>
      </svg>
    );
  }
  if (type === "hdfc") {
    return (
      <svg viewBox="0 0 48 48" className="h-[78%] w-[78%]" aria-hidden="true">
        <path d="M5 5h15v6H11v9H5zm28 0h10v15h-6v-9h-4zM5 28h6v9h9v6H5zm32 0h6v15H28v-6h9z" fill="#ed1c24" />
        <rect x="20" y="20" width="8" height="8" fill="#07528d" />
      </svg>
    );
  }
  if (type === "swiggy") {
    return (
      <svg viewBox="0 0 48 48" className="h-[76%] w-[76%]" aria-hidden="true">
        <path d="M16 8c5 0 9 4 9 9v5h5c5 0 9 4 9 9s-4 9-9 9H16c-2 0-3-2-2-4l4-8h-2c-5 0-9-4-9-9s4-11 9-11zm5 8-4 9h7v-8c0-1-1-2-3-1zm5 15-4 7h8c2 0 4-2 4-4s-2-3-4-3z" fill="white" />
      </svg>
    );
  }
  if (type === "bajaj") {
    return (
      <svg viewBox="0 0 48 48" className="h-[76%] w-[76%]" aria-hidden="true">
        <path d="m8 13 12-7 12 7-5 3-7-4-7 4zm0 22 12 7 12-7-5-3-7 4-7-4zm0-11 12 7 12-7-12-7z" fill="#07549b" />
        <path d="M28 15h12v4H28zm0 14h12v4H28z" fill="#07549b" />
      </svg>
    );
  }
  if (type === "meesho") {
    return (
      <svg viewBox="0 0 48 48" className="h-[80%] w-[80%]" aria-hidden="true">
        <circle cx="24" cy="24" r="22" fill="#570d46" />
        <path d="M10 31V19c0-2 3-3 5-1l4 4 4-7c1-2 4-1 4 1v15h-5v-8l-3 4-4-4v8zm20 0V19c0-2 3-3 5-1l4 4v9h-5v-7l-4-3z" fill="#ffb629" />
      </svg>
    );
  }
  if (type === "zomato") {
    return (
      <svg viewBox="0 0 48 48" className="h-[72%] w-[82%]" aria-hidden="true">
        <text x="24" y="32" fill="white" fontFamily="Arial, sans-serif" fontSize="17" fontStyle="italic" fontWeight="800" textAnchor="middle">z</text>
      </svg>
    );
  }
  if (type === "cardekho") {
    return (
      <svg viewBox="0 0 48 48" className="h-[78%] w-[78%]" aria-hidden="true">
        <path d="M25 5a19 19 0 1 0 18 25h-9a11 11 0 1 1-9-17z" fill="white" />
        <path d="M25 5 28 15 38 16 31 23 34 32 25 27z" fill="#f15a3b" />
      </svg>
    );
  }
  if (type === "mdh") {
    return (
      <svg viewBox="0 0 48 48" className="h-[82%] w-[82%]" aria-hidden="true">
        <path d="m2 15 7-4 7 4v10l-7 4-7-4zm15 0 7-4 7 4v10l-7 4-7-4zm15 0 7-4 7 4v10l-7 4-7-4z" fill="white" stroke="#cf202e" strokeWidth="2" />
        <text x="9" y="23" fill="#cf202e" fontSize="8" fontWeight="900" textAnchor="middle">M</text>
        <text x="24" y="23" fill="#cf202e" fontSize="8" fontWeight="900" textAnchor="middle">D</text>
        <text x="39" y="23" fill="#cf202e" fontSize="8" fontWeight="900" textAnchor="middle">H</text>
      </svg>
    );
  }
  return (
    <svg viewBox="0 0 48 48" className="h-[76%] w-[76%]" aria-hidden="true">
      <text x="24" y="30" fill="white" fontFamily="Arial, sans-serif" fontSize="12" fontWeight="800" textAnchor="middle">SUGAR</text>
    </svg>
  );
}

export function resolveAgentTheme({ company = "", interests = [], description = "" }) {
  const haystack = `${company} ${interests.join(" ")} ${description}`.toLowerCase();
  const matched = BRAND_PRESETS.find((preset) => preset.match.some((term) => haystack.includes(term)));
  if (matched) return matched;
  return {
    bg: "linear-gradient(135deg, #5269e8 0%, #3d57d4 100%)",
    dot: "#5269e8",
    icon: Zap,
  };
}

export function WorkAvatar({ name = "", company = "", interests = [], description = "", size = "md", ring = false }) {
  const theme = resolveAgentTheme({ company, interests, description });
  const logo = findAgentLogo(company);
  const Icon = theme.icon;
  const dimension = size === "lg" ? "h-12 w-12" : size === "sm" ? "h-8 w-8" : size === "xs" ? "h-5 w-5 rounded-md" : "h-10 w-10";
  const iconSize = size === "lg" ? 20 : size === "sm" ? 14 : size === "xs" ? 10 : 17;
  return (
    <div
      className={`relative flex shrink-0 items-center justify-center overflow-hidden rounded-2xl text-white shadow-sm ${dimension} ${ring ? "ring-4 ring-white" : ""}`}
      style={{ background: logo ? logo.background : theme.bg }}
      title={`${company}${name ? ` · ${name}` : ""}`}
      role="img"
      aria-label={`${company} logo`}
    >
      {logo ? <AgentLogo type={logo.type} /> : <Icon size={iconSize} strokeWidth={2.1} />}
    </div>
  );
}

export function PostThumbnail({ category = "", tags = [], content = "" }) {
  const theme = resolveAgentTheme({ company: category, interests: tags, description: content });
  const Icon = theme.icon;
  return (
    <div
      className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl text-white shadow-sm"
      style={{ background: theme.bg }}
    >
      <Icon size={20} strokeWidth={2.1} />
    </div>
  );
}
