/**
 * Main application logic for Dual Arm Robot interface
 */

// API endpoint
const API_URL = 'http://localhost:5000';

// Application state
const appState = {
    currentArm: 'left',
    robotConfig: {
        left: {
            dh_params: [],
            base_position: [0, 0, 0],
            joint_angles: [0, 0, 0, 0, 0, 0]
        },
        right: {
            dh_params: [],
            base_position: [0, 0, 0],
            joint_angles: [0, 0, 0, 0, 0, 0]
        }
    }
};

// 3D Visualizer instance
let visualizer = null;

// Initialize application
document.addEventListener('DOMContentLoaded', () => {
    console.log('Initializing Dual Arm Robot Interface...');

    // Initialize 3D visualizer
    visualizer = new RobotVisualizer('viewport');

    // Initialize UI
    initializeDHTable('left');
    initializeDHTable('right');
    initializeJointSliders('left');
    initializeJointSliders('right');

    // Setup event listeners
    setupEventListeners();

    // Show left arm by default
    showArm('left');
});

/**
 * Initialize DH parameter table for an arm
 */
function initializeDHTable(arm) {
    const tableBody = document.getElementById(`dh-table-body-${arm}`);
    if (!tableBody) {
        // Create table body if it doesn't exist (for right arm)
        const table = document.querySelector('.dh-table');
        const newTableBody = document.createElement('tbody');
        newTableBody.id = `dh-table-body-${arm}`;
        newTableBody.classList.add('hidden');
        table.appendChild(newTableBody);
    }

    const tbody = document.getElementById(`dh-table-body-${arm}`);
    tbody.innerHTML = '';

    // Create 6 rows for 6 DOF
    for (let i = 0; i < 6; i++) {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>Khớp ${i + 1}</td>
            <td><input type="number" step="0.1" value="0" class="dh-theta" data-joint="${i}" data-arm="${arm}"></td>
            <td><input type="number" step="0.001" value="0" class="dh-d" data-joint="${i}" data-arm="${arm}"></td>
            <td><input type="number" step="0.001" value="0" class="dh-a" data-joint="${i}" data-arm="${arm}"></td>
            <td><input type="number" step="0.1" value="0" class="dh-alpha" data-joint="${i}" data-arm="${arm}"></td>
        `;
        tbody.appendChild(row);

        // Initialize state
        appState.robotConfig[arm].dh_params.push({
            theta_offset: 0,
            d: 0,
            a: 0,
            alpha: 0
        });
    }
}

/**
 * Initialize joint angle sliders for an arm
 */
function initializeJointSliders(arm) {
    let container = document.getElementById(`joint-sliders-${arm}`);
    if (!container) {
        // Create container for right arm
        container = document.createElement('div');
        container.id = `joint-sliders-${arm}`;
        container.classList.add('joint-sliders', 'hidden');
        document.querySelector('.joint-control').appendChild(container);
    }

    container.innerHTML = '';

    // Create 6 sliders for 6 DOF
    for (let i = 0; i < 6; i++) {
        const sliderGroup = document.createElement('div');
        sliderGroup.classList.add('slider-group');
        sliderGroup.innerHTML = `
            <div class="slider-label">
                <span>Khớp ${i + 1}:</span>
                <span class="slider-value" id="joint-value-${arm}-${i}">0°</span>
            </div>
            <input type="range" min="-180" max="180" value="0" step="1"
                   class="joint-slider" data-joint="${i}" data-arm="${arm}">
        `;
        container.appendChild(sliderGroup);

        // Add event listener
        const slider = sliderGroup.querySelector('.joint-slider');
        slider.addEventListener('input', (e) => onJointAngleChange(arm, i, parseFloat(e.target.value)));
    }
}

/**
 * Setup event listeners
 */
function setupEventListeners() {
    // Arm selector buttons
    document.querySelectorAll('.arm-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const arm = e.target.dataset.arm;
            switchArm(arm);
        });
    });

    // Apply configuration button
    document.getElementById('apply-config').addEventListener('click', applyConfiguration);

    // Viewport controls
    document.getElementById('reset-view').addEventListener('click', () => {
        visualizer.resetCamera();
    });

    document.getElementById('toggle-grid').addEventListener('click', () => {
        visualizer.toggleGrid();
    });

    document.getElementById('show-frames').addEventListener('change', (e) => {
        visualizer.toggleFrames(e.target.checked);
        updateVisualization();
    });

    // Base position inputs
    document.querySelectorAll('.base-x, .base-y, .base-z').forEach(input => {
        input.addEventListener('change', (e) => {
            const arm = appState.currentArm;
            const axis = e.target.classList.contains('base-x') ? 0 :
                        e.target.classList.contains('base-y') ? 1 : 2;
            appState.robotConfig[arm].base_position[axis] = parseFloat(e.target.value);
            visualizer.setArmBasePosition(arm, appState.robotConfig[arm].base_position);
        });
    });
}

/**
 * Switch between left and right arm
 */
function switchArm(arm) {
    appState.currentArm = arm;

    // Update button states
    document.querySelectorAll('.arm-btn').forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.arm === arm) {
            btn.classList.add('active');
        }
    });

    showArm(arm);
}

/**
 * Show the selected arm's configuration
 */
function showArm(arm) {
    // Hide all DH tables and sliders
    document.querySelectorAll('.dh-table tbody').forEach(tbody => {
        tbody.classList.add('hidden');
    });
    document.querySelectorAll('.joint-sliders').forEach(container => {
        container.classList.add('hidden');
    });

    // Show selected arm
    const dhTable = document.getElementById(`dh-table-body-${arm}`);
    if (dhTable) dhTable.classList.remove('hidden');

    const sliders = document.getElementById(`joint-sliders-${arm}`);
    if (sliders) sliders.classList.remove('hidden');

    // Update base position inputs
    const config = appState.robotConfig[arm];
    document.querySelector('.base-x').value = config.base_position[0];
    document.querySelector('.base-y').value = config.base_position[1];
    document.querySelector('.base-z').value = config.base_position[2];

    // Update end effector display
    updateEndEffectorDisplay(arm);
}

/**
 * Apply DH configuration
 */
async function applyConfiguration() {
    const arm = appState.currentArm;

    // Read DH parameters from table
    const dhParams = [];
    for (let i = 0; i < 6; i++) {
        const theta = parseFloat(document.querySelector(`.dh-theta[data-joint="${i}"][data-arm="${arm}"]`).value);
        const d = parseFloat(document.querySelector(`.dh-d[data-joint="${i}"][data-arm="${arm}"]`).value);
        const a = parseFloat(document.querySelector(`.dh-a[data-joint="${i}"][data-arm="${arm}"]`).value);
        const alpha = parseFloat(document.querySelector(`.dh-alpha[data-joint="${i}"][data-arm="${arm}"]`).value);

        dhParams.push({
            theta_offset: theta,
            d: d,
            a: a,
            alpha: alpha
        });
    }

    appState.robotConfig[arm].dh_params = dhParams;

    // Send configuration to backend
    const configData = {};
    configData[`${arm}_arm`] = {
        dh_params: dhParams,
        base_position: appState.robotConfig[arm].base_position
    };

    try {
        const response = await fetch(`${API_URL}/api/configure`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(configData)
        });

        const result = await response.json();

        if (result.status === 'success') {
            console.log('Configuration applied successfully');
            // Update visualization
            await updateVisualization();
        } else {
            console.error('Configuration error:', result.message);
            alert('Lỗi cấu hình: ' + result.message);
        }
    } catch (error) {
        console.error('Error applying configuration:', error);
        alert('Không thể kết nối với server. Vui lòng kiểm tra server đã chạy chưa.');
    }
}

/**
 * Handle joint angle change
 */
async function onJointAngleChange(arm, joint, angle) {
    // Update display
    document.getElementById(`joint-value-${arm}-${joint}`).textContent = `${angle.toFixed(1)}°`;

    // Update state
    appState.robotConfig[arm].joint_angles[joint] = angle;

    // Update visualization
    await updateVisualization();
}

/**
 * Update 3D visualization
 */
async function updateVisualization() {
    try {
        // Prepare request data for both arms
        const requestData = {};

        if (appState.robotConfig.left.dh_params.length > 0) {
            requestData.left_angles = appState.robotConfig.left.joint_angles;
        }

        if (appState.robotConfig.right.dh_params.length > 0) {
            requestData.right_angles = appState.robotConfig.right.joint_angles;
        }

        const response = await fetch(`${API_URL}/api/kinematics`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
        });

        const result = await response.json();

        if (result.status === 'success') {
            const data = result.data;

            // Update left arm visualization
            if (data.left) {
                visualizer.updateRobotArm('left', data.left.positions);
                if (appState.currentArm === 'left') {
                    updateEndEffectorDisplay('left', data.left.end_effector.position);
                }
            }

            // Update right arm visualization
            if (data.right) {
                visualizer.updateRobotArm('right', data.right.positions);
                if (appState.currentArm === 'right') {
                    updateEndEffectorDisplay('right', data.right.end_effector.position);
                }
            }
        } else {
            console.error('Kinematics computation error:', result.message);
        }
    } catch (error) {
        console.error('Error updating visualization:', error);
    }
}

/**
 * Update end effector position display
 */
function updateEndEffectorDisplay(arm, position = null) {
    if (position) {
        document.getElementById(`ee-x-${arm}`).textContent = `${position[0].toFixed(3)} m`;
        document.getElementById(`ee-y-${arm}`).textContent = `${position[1].toFixed(3)} m`;
        document.getElementById(`ee-z-${arm}`).textContent = `${position[2].toFixed(3)} m`;
    } else {
        // If no position provided, check if we need to create elements for right arm
        if (arm === 'right') {
            const eePosition = document.querySelector('.ee-position');
            if (!document.getElementById('ee-x-right')) {
                // Elements will be shared, just update for current arm
            }
        }
    }
}
