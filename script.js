/*
  script.js

  Handles interactivity for the BMI calculator website including:
  - BMI calculation with unit conversion
  - Categorisation of BMI
  - Personalised health tips based on BMI, age, gender, activity level and ethnicity
  - Local storage of BMI results and rendering of a trend chart with Chart.js
  - Responsive navigation menu toggle
*/

document.addEventListener('DOMContentLoaded', () => {
  const navToggle = document.getElementById('nav-toggle');
  const navMenu = document.getElementById('nav-menu');
  const form = document.getElementById('bmi-form');
  const resultDiv = document.getElementById('result');
  const trendContainer = document.getElementById('trend-container');
  const trendCanvas = document.getElementById('trendChart');
  let trendChart;

  // Toggle mobile navigation menu
  navToggle?.addEventListener('click', () => {
    navMenu.classList.toggle('open');
  });

  // Fetch history and render chart on page load if available
  // Render BMI trend chart only if Chart.js is available and a chart container exists
  const history = getBmiHistory();
  if (typeof Chart !== 'undefined' && history.length > 0 && trendContainer && trendCanvas) {
    renderTrendChart(history);
    trendContainer.style.display = 'block';
  }

  // Form submission handler
  form?.addEventListener('submit', (e) => {
    e.preventDefault();
    const heightValue = parseFloat(document.getElementById('height').value);
    const weightValue = parseFloat(document.getElementById('weight').value);
    const heightUnit = document.getElementById('height-unit').value;
    const weightUnit = document.getElementById('weight-unit').value;
    const ageValue = parseFloat(document.getElementById('age').value);
    const genderValue = document.getElementById('gender').value;
    const activityValue = document.getElementById('activity').value;
    const ethnicityValue = document.getElementById('ethnicity').value;

    // Validate inputs
    if (isNaN(heightValue) || isNaN(weightValue) || heightValue <= 0 || weightValue <= 0) {
      showError('Please enter a valid height and weight.');
      return;
    }

    // Convert units
    let heightInMeters;
    if (heightUnit === 'cm') {
      heightInMeters = heightValue / 100;
    } else {
      heightInMeters = heightValue * 0.0254;
    }
    let weightInKg;
    if (weightUnit === 'kg') {
      weightInKg = weightValue;
    } else {
      weightInKg = weightValue * 0.453592;
    }

    // Calculate BMI
    const bmiRaw = weightInKg / (heightInMeters ** 2);
    const bmi = parseFloat(bmiRaw.toFixed(1));
    const category = getBmiCategory(bmi);
    const interpretation = getInterpretation(bmi);
    const tips = getPersonalizedTips({
      bmi,
      age: ageValue,
      gender: genderValue,
      activity: activityValue,
      ethnicity: ethnicityValue,
    });

    // Save to history and update chart
    saveBmiToHistory(bmi);
    const updatedHistory = getBmiHistory();
    renderTrendChart(updatedHistory);
    trendContainer.style.display = 'block';

    // Display results
    resultDiv.style.display = 'block';
    resultDiv.innerHTML = `
      <p><strong>Your BMI:</strong> ${bmi}</p>
      <p><strong>Category:</strong> ${category}</p>
      <p>${interpretation}</p>
      <p>${tips}</p>
      <p><a href="bmi-info.html">Learn more about what this means.</a></p>
    `;
  });

  /* Body Fat Percentage Calculator
     If a form with ID 'body-fat-form' exists on the page, register a handler that
     calculates body fat percentage using the U.S. Navy method. The formula differs
     for men and women. Inputs are waist, hip, neck and height. Units may be cm
     or inches, which are converted appropriately. Results are displayed in the
     element with ID 'body-fat-result'.
  */
  const bodyFatForm = document.getElementById('body-fat-form');
  const bodyFatResult = document.getElementById('body-fat-result');
  if (bodyFatForm && bodyFatResult) {
    bodyFatForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const gender = document.getElementById('bf-gender').value;
      const waist = parseFloat(document.getElementById('bf-waist').value);
      const hip = parseFloat(document.getElementById('bf-hip').value);
      const neck = parseFloat(document.getElementById('bf-neck').value);
      const height = parseFloat(document.getElementById('bf-height').value);
      const unit = document.getElementById('bf-unit').value;
      // Validate
      if (!gender || isNaN(waist) || isNaN(neck) || isNaN(height) || waist <= 0 || neck <= 0 || height <= 0) {
        bodyFatResult.innerHTML = '<p style="color:red;">Please complete all required measurements.</p>';
        return;
      }
      // Convert to inches for formula if input unit is cm
      let waistIn = waist;
      let hipIn = hip;
      let neckIn = neck;
      let heightIn = height;
      if (unit === 'cm') {
        waistIn = waist / 2.54;
        hipIn = hip / 2.54;
        neckIn = neck / 2.54;
        heightIn = height / 2.54;
      }
      // Use U.S. Navy body fat formula
      let bodyFat;
      if (gender === 'male') {
        bodyFat = 495 / (1.0324 - 0.19077 * Math.log10(waistIn - neckIn) + 0.15456 * Math.log10(heightIn)) - 450;
      } else if (gender === 'female') {
        if (isNaN(hip) || hip <= 0) {
          bodyFatResult.innerHTML = '<p style="color:red;">Please enter your hip measurement.</p>';
          return;
        }
        // convert hip to inches if cm
        hipIn = (unit === 'cm') ? hip / 2.54 : hip;
        bodyFat = 495 / (1.29579 - 0.35004 * Math.log10(waistIn + hipIn - neckIn) + 0.22100 * Math.log10(heightIn)) - 450;
      } else {
        bodyFatResult.innerHTML = '<p style="color:red;">Please select your gender.</p>';
        return;
      }
      const bfPercentage = parseFloat(bodyFat.toFixed(1));
      const bfCategory = getBodyFatCategory(bfPercentage, gender);
      bodyFatResult.style.display = 'block';
      bodyFatResult.innerHTML = `
        <p><strong>Your body fat percentage:</strong> ${bfPercentage}%</p>
        <p><strong>Category:</strong> ${bfCategory}</p>
        <p><a href="health-tips.html">Explore tips to improve your body composition.</a></p>
      `;
    });
  }

  /**
   * Determine body fat category based on gender and percent.
   * Categories differ for men and women. Source: American Council on Exercise.
   * @param {number} percent
   * @param {string} gender
   * @returns {string}
   */
  function getBodyFatCategory(percent, gender) {
    if (gender === 'male') {
      if (percent < 6) return 'Essential fat';
      if (percent >= 6 && percent <= 13) return 'Athletes';
      if (percent > 13 && percent <= 17) return 'Fitness';
      if (percent > 17 && percent <= 24) return 'Average';
      return 'Obese';
    }
    if (gender === 'female') {
      if (percent < 14) return 'Essential fat';
      if (percent >= 14 && percent <= 20) return 'Athletes';
      if (percent > 20 && percent <= 24) return 'Fitness';
      if (percent > 24 && percent <= 31) return 'Average';
      return 'Obese';
    }
    return '';
  }

  /**
   * Show error message in result div.
   * @param {string} msg
   */
  function showError(msg) {
    resultDiv.style.display = 'block';
    resultDiv.innerHTML = `<p style="color: red;">${msg}</p>`;
  }

  /**
   * Determine BMI category based on value.
   * @param {number} bmi
   * @returns {string}
   */
  function getBmiCategory(bmi) {
    if (bmi < 18.5) return 'Underweight';
    if (bmi >= 18.5 && bmi <= 24.9) return 'Normal weight';
    if (bmi >= 25 && bmi <= 29.9) return 'Overweight';
    return 'Obesity';
  }

  /**
   * Basic interpretation string for BMI category.
   * @param {number} bmi
   * @returns {string}
   */
  function getInterpretation(bmi) {
    if (bmi < 18.5) return 'A BMI below 18.5 suggests you may be underweight. Consider speaking to a healthcare professional about maintaining a healthy diet.';
    if (bmi >= 18.5 && bmi <= 24.9) return 'Your BMI is in the healthy range. Keep up your balanced diet and active lifestyle!';
    if (bmi >= 25 && bmi <= 29.9) return 'A BMI between 25 and 29.9 falls into the overweight range. Incorporating regular exercise and mindful eating can help reach a healthier weight.';
    return 'A BMI of 30 or above indicates obesity. It’s important to consult a healthcare provider to develop a safe weight-loss plan.';
  }

  /**
   * Provide personalised health tips based on BMI and additional user information.
   * @param {Object} opts
   * @returns {string}
   */
  function getPersonalizedTips(opts) {
    const { bmi, age, gender, activity, ethnicity } = opts;
    let advice = '';
    // Age-based tips
    if (age && age > 0) {
      if (age < 18) {
        advice += 'As you are under 18, please refer to a paediatric growth chart or speak with your doctor for personalised guidance. ';
      } else if (age >= 65) {
        advice += 'For adults over 65, muscle loss and changes in body composition can affect BMI; consider discussing alternative measures with your doctor. ';
      }
    }
    // Activity level tips
    if (activity === 'sedentary') {
      advice += 'Try incorporating light physical activity into your daily routine, such as walking or stretching. ';
    } else if (activity === 'light') {
      advice += 'Maintaining light activity is great—consider adding moderate exercises like cycling or swimming. ';
    } else if (activity === 'moderate') {
      advice += 'Your moderate activity level is beneficial; combining strength and cardio training can further improve your health. ';
    } else if (activity === 'very') {
      advice += 'With a very active lifestyle, ensure you’re fueling your body adequately with balanced nutrition. ';
    } else if (activity === 'athlete') {
      advice += 'Athletes often have higher BMIs due to muscle mass; body fat percentage is a better indicator for you. Consider using our body fat calculator. ';
    }
    // Ethnicity-specific tips
    if (ethnicity === 'asian' || ethnicity === 'african') {
      advice += 'Research suggests that some ethnic groups may experience health risks at lower BMI values. Keep regular check-ups with your healthcare provider. ';
    }
    // Gender-specific notes
    if (gender === 'female' && bmi >= 25) {
      advice += 'As a woman, maintaining healthy weight can improve hormonal balance and reduce risks of chronic conditions. ';
    }
    if (gender === 'male' && bmi >= 25) {
      advice += 'Men with elevated BMIs should monitor their waist circumference to assess abdominal fat-related risks. ';
    }
    if (!advice) {
      advice = 'Continue making healthy choices that align with your lifestyle and consult a healthcare professional if you have concerns.';
    }
    return advice.trim();
  }

  /**
   * Save BMI value with timestamp to local storage.
   * @param {number} bmi
   */
  function saveBmiToHistory(bmi) {
    const history = getBmiHistory();
    const entry = {
      bmi: bmi,
      timestamp: new Date().toISOString(),
    };
    history.push(entry);
    try {
      localStorage.setItem('bmiHistory', JSON.stringify(history));
    } catch (e) {
      console.warn('Unable to save BMI history', e);
    }
  }

  /**
   * Retrieve BMI history from local storage.
   * @returns {Array<{bmi:number, timestamp:string}>}
   */
  function getBmiHistory() {
    const raw = localStorage.getItem('bmiHistory');
    if (!raw) return [];
    try {
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : [];
    } catch (e) {
      console.warn('Failed to parse BMI history', e);
      return [];
    }
  }

  /**
   * Render BMI trend line chart using Chart.js
   * @param {Array<{bmi:number, timestamp:string}>} history
   */
  function renderTrendChart(history) {
    const labels = history.map(entry => {
      const date = new Date(entry.timestamp);
      return date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
    });
    const dataPoints = history.map(entry => entry.bmi);
    // Destroy existing chart instance if it exists to avoid duplication
    if (trendChart) {
      trendChart.destroy();
    }
    trendChart = new Chart(trendCanvas.getContext('2d'), {
      type: 'line',
      data: {
        labels: labels,
        datasets: [{
          label: 'BMI',
          data: dataPoints,
          fill: false,
          borderColor: '#28A745',
          tension: 0.1,
          pointBackgroundColor: '#FFC107',
        }],
      },
      options: {
        responsive: true,
        plugins: {
          legend: {
            display: false,
          },
          tooltip: {
            callbacks: {
              label: (context) => `BMI: ${context.parsed.y}`,
            },
          },
        },
        scales: {
          x: {
            title: {
              display: true,
              text: 'Date',
            },
          },
          y: {
            title: {
              display: true,
              text: 'BMI Value',
            },
            suggestedMin: 0,
            suggestedMax: 40,
          },
        },
      },
    });
  }
});