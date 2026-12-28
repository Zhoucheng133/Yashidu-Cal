<template>
  <svg viewBox="0 0 700 200" fill="none" aria-hidden="true">
    <defs>
      <linearGradient id="hill" x2="0" y2="1">
        <stop stop-color="#66baa1" />
        <stop offset="1" stop-color="#b2e6c4" />
      </linearGradient>
      <linearGradient id="fade">
        <stop stop-color="#e6f6f0" />
        <stop offset=".45" stop-color="#e6f6f0" stop-opacity="0" />
      </linearGradient>
      <g id="tree">
        <path d="M0 0l-6 15h3l-6 12h7v5h4v-5h7L3 15h3Z" fill="currentColor" />
      </g>
    </defs>
    <circle cx="481" cy="72" r="44" fill="#fff0be" />
    <path
      fill="#ffffffaa"
      d="M265 63q4-10 23-10q19-30 48-3q24-2 26 13ZM550 30q7-9 21-8q18-21 36-2q21 0 26 10Z"
    />
    <path
      fill="#bde6d8"
      d="M0 150L237 79l34 8 112-45 58 32 29-7 48 15 101-42 81 30v130H0Z"
    />
    <path
      fill="#98d5c3"
      d="M0 140L210 86l60 12 63-13 109 24 92-40 31 9 94-34 41 15v141H0Z"
    />
    <path fill="url(#hill)" d="M0 100Q202 58 414 130Q534 98 700 71V200H0Z" />
    <g color="#56ad91">
      <use
        v-for="i in 39"
        :key="i"
        href="#tree"
        :transform="
          'translate(' +
          (415 + i * 8) +
          ' ' +
          (126 - i * 1.6) +
          ') scale(' +
          (0.26 + ((i * 7) % 11) * 0.056) +
          ')'
        "
      />
    </g>
    <path fill="#ade2b8" d="M0 110Q195 82 430 135Q574 102 700 95v105H0Z" />
    <path fill="#73bf93" d="M0 125Q203 106 389 161L700 105V200H0Z" />
    <path fill="#409b81" d="M700 124Q566 114 377 200H700Z" />
    <path
      d="M414 121C606 137 257 133 430 200H231C159 139 565 139 414 121"
      fill="#f8f8df"
    />
    <path
      d="M414 121C588 137 236 134 416 200H245C171 143 570 140 414 121"
      fill="#6e9191"
    />
    <path
      d="M422 122C580 137 205 139 326 206"
      stroke="#fefbf0"
      stroke-width="3"
      stroke-dasharray="16 13"
    />
    <path fill="#267e69" d="M700 145Q560 144 478 200H700Z" />
    <g color="#206654">
      <use href="#tree" transform="translate(664 77) scale(2.6)" />
      <use href="#tree" transform="translate(638 111) scale(1.7)" />
      <use href="#tree" transform="translate(695 98) scale(2)" />
    </g>
    <g transform="translate(556 35)">
      <ellipse cx="3" cy="150" rx="58" ry="5" fill="#165845" opacity=".35" />
      <path
        stroke="#214941"
        stroke-width="7"
        d="M-6 47l-36 104M7 47l35 104M0 47v95"
      />
      <path
        stroke="#ffb149"
        stroke-width="9"
        d="M-6 47l-28 81M7 47l27 81M0 47v71"
      />
      <rect x="-22" y="39" width="44" height="10" rx="3" fill="#163b38" />
      <rect
        x="-15"
        y="0"
        width="30"
        height="41"
        rx="6"
        stroke="#204c48"
        stroke-width="5"
      />
      <rect x="-20" y="10" width="40" height="27" rx="4" fill="#ffad44" />
      <rect x="-28" y="12" width="28" height="18" rx="3" fill="#1e4845" />
      <ellipse
        cx="-27"
        cy="21"
        rx="6"
        ry="10"
        fill="#123938"
        stroke="#40807b"
        stroke-width="3"
      />
      <rect x="6" y="15" width="18" height="16" rx="2" fill="#fff3cd" />
      <rect x="9" y="18" width="12" height="7" fill="#204845" />
    </g>
    <path fill="url(#fade)" d="M0 0h700v200H0Z" />
  </svg>
</template>
