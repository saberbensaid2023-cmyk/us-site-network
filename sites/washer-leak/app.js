(function (root) {
  "use strict";

  const RESULTS = {
    back_fill: {
      title: "Start with the water-supply connections",
      summary: "Water appearing near the back while the washer fills can point to an inlet hose, hose washer, connection, or water-inlet area. The symptom alone cannot identify which one.",
      checks: [
        "With the washer stopped and the floor dry, look from a safe position for drips around the visible supply hoses and wall valves.",
        "Check whether a hose looks kinked, cracked, or visibly loose. Do not pull the washer out if doing so could strain hoses or expose wet electrical connections.",
        "If a connection is wet or damaged, keep the supply valves closed and arrange a repair rather than running another cycle."
      ],
      caution: "Do not loosen a pressurized hose or touch electrical connections. If water is near an outlet, plug, or wiring, stay clear and seek qualified help."
    },
    front_fill: {
      title: "Check the dispenser and door area first",
      summary: "A leak at the front during filling may involve the detergent dispenser, excess suds, an overloaded washer, or water escaping around the door seal. The exact design matters.",
      checks: [
        "Once the washer is off, look for detergent residue or visible blockage around the dispenser opening.",
        "Check whether the door seal has visible tears, trapped clothing, or debris—without pulling or stretching the seal.",
        "Note the detergent type and amount used; excess suds can push water out of some machines."
      ],
      caution: "Do not run another cycle just to reproduce the leak. A torn seal or internal hose should be assessed using the model's service information."
    },
    under_spin: {
      title: "A leak during spin needs careful inspection",
      summary: "Water under the washer during spin can be associated with a drain hose or pump area, a seal, or water splashing from an unbalanced load. These causes cannot be distinguished from timing alone.",
      checks: [
        "Keep the washer off and note whether the load was unusually heavy or uneven.",
        "From outside the machine, look for visible hose damage or water trails. Do not remove panels.",
        "Record whether the leak began before, during, or after the high-speed spin."
      ],
      caution: "Do not tip the washer or open internal panels. If water is coming from underneath, arrange a qualified inspection before using it again."
    },
    under_drain: {
      title: "Focus on the drain path",
      summary: "A puddle that appears while water is being pumped out may involve the drain hose, its connection, a pump/filter cover, or the household drain. The washer model determines which parts are accessible.",
      checks: [
        "Look for water around the visible drain-hose connection and where the hose enters the household drain.",
        "Check for an obvious kink or a hose that has slipped out of position.",
        "If your owner's manual describes an external pump-filter access procedure, read it first and follow its water-drain precautions."
      ],
      caution: "Do not open a filter cover while the drum may contain hot water. If the leak is from inside the cabinet or the drain connection is inaccessible, call a technician."
    },
    back_off: {
      title: "A constant-supply leak may continue when the washer is off",
      summary: "If water appears while no cycle is running, a supply hose, shutoff valve, or water-inlet valve may be involved. A leak can continue as long as the supply is pressurized.",
      checks: [
        "If safe and accessible, close both washer water-supply valves.",
        "Look for visible drips at the supply hoses and wall valves without disconnecting anything.",
        "If the leak stops after closing the valves, tell the technician that the leak occurred while the washer was off."
      ],
      caution: "If the valves cannot be reached safely or water is spreading toward electrical equipment, stay clear and get urgent qualified help."
    },
    front_wash: {
      title: "Inspect the visible door and dispenser areas",
      summary: "Water at the front during the wash phase can be related to the door seal, detergent drawer, oversudsing, or a load caught near the door. Confirm the exact source before considering parts.",
      checks: [
        "With the washer off, look for fabric caught between the door and seal.",
        "Look for visible damage or debris on the door seal; do not stretch it.",
        "Check the detergent drawer for overflow residue and note how much detergent was used."
      ],
      caution: "Do not run another wash to test the theory. If the seal is torn or water is coming from inside the cabinet, arrange service."
    },
    under_unknown: {
      title: "Narrow down whether the water is from the washer or a nearby connection",
      summary: "A puddle under the machine without a clear timing clue can come from several places, including hoses, the drain path, a pump area, or a seal.",
      checks: [
        "Keep the washer off and, if safe, close its water-supply valves.",
        "Once the area is safe and dry, note whether the first visible wet spot is at the front, back, or directly underneath.",
        "Do not move or tilt the washer if doing so could strain hoses or expose wet electrical parts."
      ],
      caution: "If you cannot identify the source safely, a technician should inspect it before the next cycle."
    },
    default: {
      title: "Use the leak's location and timing as clues",
      summary: "The current answers do not narrow the cause enough to identify a likely component. A short observation record can help a technician diagnose it without unnecessary part replacement.",
      checks: [
        "Keep the washer off and close the supply valves if they are safely accessible.",
        "When the area is safe, note where the first water appears and whether the leak happens while filling, washing, spinning, draining, or when off.",
        "Take a photo of the visible water trail and the washer model label without moving the machine."
      ],
      caution: "Do not run another cycle to reproduce a leak. Stay away from wet electrical equipment."
    }
  };

  function diagnoseLeak(location, timing) {
    if (!["front", "back", "under", "unknown"].includes(location) ||
        !["fill", "wash", "spin", "drain", "off", "unknown"].includes(timing)) {
      throw new Error("Choose a valid leak location and timing.");
    }
    const key = location + "_" + timing;
    if (RESULTS[key]) return RESULTS[key];

    const locationGuidance = {
      front: {
        title: "Start with the visible door and dispenser area",
        summary: "Water seen at the front can come from the door seal, detergent dispenser, or water traveling down from another part of the washer. The timing helps narrow the path, but the visible puddle is not proof of the source.",
        checks: [
          "With the washer off and the area safe, look for visible debris or damage around the door seal.",
          "Check the detergent drawer front for residue or signs that water overflowed there.",
          "Note whether the first water appears at the top-front, around the door, or at the bottom edge."
        ],
        caution: "Do not run another cycle to reproduce the leak. If water comes from inside the cabinet or the seal is torn, arrange service."
      },
      back: {
        title: "Start with visible rear hose and drain connections",
        summary: "Water near the rear may involve a supply hose, faucet connection, drain hose, or water tracking down from another area. The cycle stage is an important clue.",
        checks: [
          "From a dry, safe position, inspect visible hose sections and connection areas for cracks or wetness.",
          "Do not pull the washer out if doing so could strain hoses or expose wet electrical parts.",
          "Record whether water appears during filling, draining, spinning, or while the washer is idle."
        ],
        caution: "Do not loosen pressurized hoses or touch electrical connections. Close accessible supply valves only if safe."
      },
      under: {
        title: "A puddle underneath does not identify the failed part",
        summary: "Water can travel from a hose, dispenser, door seal, drain connection, pump area, or internal seal before collecting under the cabinet. Timing is needed to narrow the possibilities.",
        checks: [
          "Keep the washer off and note when the water was first seen.",
          "From a safe position, look for a visible wet trail around the outside of the machine.",
          "Do not tip the washer, reach underneath, or remove panels."
        ],
        caution: "If water appears to come from inside the cabinet, arrange a qualified inspection before using the washer again."
      },
      unknown: {
        title: "Record the first visible wet spot",
        summary: "Without a clear source location, the safest next step is to record where water first appears and when it happens. A puddle can spread far from the original leak.",
        checks: [
          "Keep the washer off and close accessible supply valves if it is safe to do so.",
          "When the area is safe and dry, note whether the wettest point is near the front, back, or directly underneath.",
          "Record the cycle stage and take a photo from a safe, dry position."
        ],
        caution: "Do not run another cycle to locate the leak. Stay away from wet electrical equipment."
      }
    };
    const timingGuidance = {
      fill: "Because it appears while water is entering, visible supply connections, the dispenser, and the fill-water path are relevant areas to note.",
      wash: "Because it appears during the wash phase, the door seal, dispenser, oversudsing, and internal tub hoses may be relevant depending on washer design.",
      spin: "Because it appears during high-speed spin, note unusual vibration and whether the leak seems to come from a drain path or underneath the cabinet.",
      drain: "Because it appears while water is pumped out, note the drain hose, its household connection, and whether the standpipe or floor drain overflows.",
      off: "Because it appears while the washer is idle, note whether water is collecting inside the drum or leaking externally from a pressurized supply connection.",
      unknown: "Because the cycle stage is uncertain, do not reproduce the leak; record the next naturally observed timing only if it can be done safely."
    };
    const locationResult = locationGuidance[location];
    return {
      title: locationResult.title,
      summary: locationResult.summary + " " + timingGuidance[timing],
      checks: locationResult.checks,
      caution: locationResult.caution
    };
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { diagnoseLeak };
  }
  if (root && root.document) {
    const form = root.document.getElementById("diagnostic-form");
    const result = root.document.getElementById("result");
    const reset = root.document.getElementById("reset-button");
    if (form && result) {
      // Guided, one-question-at-a-time flow: reduce the initial cognitive load on mobile.
      const steps = Array.from(form.querySelectorAll("fieldset"));
      const locationStep = steps[0];
      const timingStep = steps[1];
      const progress = root.document.createElement("div");
      progress.className = "diagnostic-progress";
      progress.setAttribute("role", "progressbar");
      progress.setAttribute("aria-label", "Diagnostic progress");
      progress.setAttribute("aria-valuemin", "1");
      progress.setAttribute("aria-valuemax", "2");
      progress.setAttribute("aria-valuenow", "1");
      progress.setAttribute("aria-valuetext", "Step 1 of 2");
      progress.innerHTML = '<div class="progress-copy"><strong>Step 1 of 2</strong><span>First, tell us where you noticed water.</span></div><div class="progress-track" aria-hidden="true"><span></span></div>';
      form.insertBefore(progress, form.firstChild);
      const stepControls = root.document.createElement("div");
      stepControls.className = "step-controls";
      const backButton = root.document.createElement("button");
      backButton.type = "button";
      backButton.className = "step-back";
      backButton.textContent = "Back";
      backButton.setAttribute("aria-controls", "location-step");
      backButton.hidden = true;
      const nextButton = root.document.createElement("button");
      nextButton.type = "button";
      nextButton.className = "diagnose-button step-next";
      nextButton.textContent = "Continue to timing →";
      nextButton.setAttribute("aria-controls", "timing-step");
      nextButton.disabled = true;
      stepControls.append(backButton, nextButton);
      form.insertBefore(stepControls, timingStep);
      timingStep.hidden = true;
      const submitButton = form.querySelector('button[type="submit"]');
      function showStep(number) {
        const first = number === 1;
        locationStep.hidden = !first;
        timingStep.hidden = first;
        progress.querySelector(".progress-copy strong").textContent = first ? "Step 1 of 2" : "Step 2 of 2";
        progress.querySelector(".progress-copy span").textContent = first ? "First, tell us where you noticed water." : "Now, when does the leak happen?";
        progress.querySelector(".progress-track span").style.width = first ? "50%" : "100%";
        progress.setAttribute("aria-valuenow", first ? "1" : "2");
        progress.setAttribute("aria-valuetext", first ? "Step 1 of 2" : "Step 2 of 2");
        backButton.hidden = first;
        nextButton.hidden = !first;
        submitButton.hidden = first;
      }
      form.addEventListener("change", function (event) {
        if (event.target.name === "location") nextButton.disabled = !form.querySelector('input[name="location"]:checked');
      });
      nextButton.addEventListener("click", function () {
        if (form.querySelector('input[name="location"]:checked')) {
          showStep(2);
          const legend = timingStep.querySelector("legend");
          if (legend) legend.setAttribute("tabindex", "-1"), legend.focus();
        }
      });
      backButton.addEventListener("click", function () {
        showStep(1);
        const legend = locationStep.querySelector("legend");
        if (legend) legend.setAttribute("tabindex", "-1"), legend.focus();
      });
      showStep(1);
      form.addEventListener("submit", function (event) {
        event.preventDefault();
        const data = new FormData(form);
        try {
          const answer = diagnoseLeak(data.get("location"), data.get("timing"));
          root.document.getElementById("result-title").textContent = answer.title;
          root.document.getElementById("result-summary").textContent = answer.summary;
          const list = root.document.getElementById("result-checks");
          list.replaceChildren(...answer.checks.map(function (item) {
            const li = root.document.createElement("li");
            li.textContent = item;
            return li;
          }));
          root.document.getElementById("result-caution").textContent = answer.caution;
          let reportButton = root.document.getElementById("copy-report");
          let reportStatus = root.document.getElementById("copy-report-status");
          let printButton = root.document.getElementById("print-report");
          if (!reportButton) {
            reportButton = root.document.createElement("button");
            reportButton.type = "button";
            reportButton.id = "copy-report";
            reportButton.className = "secondary copy-report";
            reportButton.textContent = "Copy summary for a technician";
            reportStatus = root.document.createElement("p");
            reportStatus.id = "copy-report-status";
            reportStatus.className = "copy-report-status";
            reportStatus.setAttribute("aria-live", "polite");
            printButton = root.document.createElement("button");
            printButton.type = "button";
            printButton.id = "print-report";
            printButton.className = "secondary print-report";
            printButton.textContent = "Print / Save as PDF";
            result.insertBefore(reportButton, result.querySelector(".disclaimer"));
            result.insertBefore(reportStatus, result.querySelector(".disclaimer"));
            result.insertBefore(printButton, result.querySelector(".disclaimer"));
            printButton.addEventListener("click", function () {
              if (typeof root.print === "function") {
                root.print();
              } else {
                reportStatus.textContent = "Printing is unavailable in this browser. You can copy the summary instead.";
              }
            });
            reportButton.addEventListener("click", async function () {
              const locationLabels = {front:"At the front",back:"At the back",under:"Under the washer",unknown:"Not sure"};
              const timingLabels = {fill:"While filling",wash:"During washing",spin:"During spin",drain:"While draining",off:"When switched off",unknown:"Not sure"};
              const report = [
                "WASHER LEAK OBSERVATION",
                "First noticed: " + locationLabels[data.get("location")],
                "Timing: " + timingLabels[data.get("timing")],
                "Guidance: " + answer.title,
                answer.summary,
                "Safe observations: " + answer.checks.join(" "),
                "Safety note: " + answer.caution,
                "This is a symptom summary, not a confirmed diagnosis or parts recommendation."
              ].join("\n\n");
              try {
                if (!root.navigator.clipboard || !root.navigator.clipboard.writeText) throw new Error("Clipboard unavailable");
                await root.navigator.clipboard.writeText(report);
                reportStatus.textContent = "Summary copied. You can paste it into a message to your technician.";
              } catch (error) {
                reportStatus.textContent = "Copy is unavailable in this browser. You can share a screenshot of this result instead.";
              }
            });
          }
          reportStatus.textContent = "";
          result.hidden = false;
          const resultTitle = root.document.getElementById("result-title");
          if (resultTitle) {
            resultTitle.setAttribute("tabindex", "-1");
            resultTitle.focus();
          }
          result.scrollIntoView({ behavior: "smooth", block: "start" });
        } catch (error) {
          root.document.getElementById("result-title").textContent = "Please answer both questions.";
          result.hidden = false;
        }
      });
      if (reset) reset.addEventListener("click", function () {
        form.reset();
        result.hidden = true;
        nextButton.disabled = true;
        showStep(1);
        const firstLegend = locationStep.querySelector("legend");
        if (firstLegend) {
          firstLegend.setAttribute("tabindex", "-1");
          firstLegend.focus();
        }
        form.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    }
  }
})(typeof window !== "undefined" ? window : null);
