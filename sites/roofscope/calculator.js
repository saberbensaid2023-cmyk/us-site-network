(function (root) {
  "use strict";
  function calculateRoof({ footprint, pitchRise, wastePercent }) {
    const values = [footprint, pitchRise, wastePercent];
    if (!values.every(Number.isFinite)) throw new TypeError("All inputs must be finite numbers.");
    if (footprint <= 0) throw new RangeError("Footprint must be greater than zero.");
    if (pitchRise < 0 || pitchRise > 12) throw new RangeError("Pitch rise must be between 0 and 12.");
    if (wastePercent < 0 || wastePercent > 30) throw new RangeError("Waste allowance must be between 0 and 30 percent.");
    const pitchMultiplier = Math.sqrt(1 + (pitchRise / 12) ** 2);
    const roofSurfaceSqFt = footprint * pitchMultiplier;
    const adjustedAreaSqFt = roofSurfaceSqFt * (1 + wastePercent / 100);
    return {
      pitchMultiplier,
      roofSurfaceSqFt,
      adjustedAreaSqFt,
      roofingSquares: adjustedAreaSqFt / 100
    };
  }
  if (typeof module !== "undefined" && module.exports) module.exports = { calculateRoof };
  root.RoofScopeCalculator = { calculateRoof };
})(typeof globalThis !== "undefined" ? globalThis : this);
