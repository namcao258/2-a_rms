/**
 * 3D Visualization using Three.js
 */

class RobotVisualizer {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.scene = null;
        this.camera = null;
        this.renderer = null;
        this.controls = null;
        this.grid = null;
        this.showFrames = true;

        // Robot visualization objects
        this.leftArmGroup = null;
        this.rightArmGroup = null;

        this.init();
        this.animate();
    }

    init() {
        // Create scene
        this.scene = new THREE.Scene();
        this.scene.background = new THREE.Color(0xf0f0f0);

        // Create camera
        const width = this.container.clientWidth;
        const height = this.container.clientHeight;
        this.camera = new THREE.PerspectiveCamera(60, width / height, 0.01, 100);
        this.camera.position.set(2, 2, 2);
        this.camera.up.set(0, 0, 1);  // Z axis points up
        this.camera.lookAt(0, 0, 0);

        // Create renderer
        this.renderer = new THREE.WebGLRenderer({ antialias: true });
        this.renderer.setSize(width, height);
        this.renderer.shadowMap.enabled = true;
        this.container.appendChild(this.renderer.domElement);

        // Add orbit controls
        this.controls = new THREE.OrbitControls(this.camera, this.renderer.domElement);
        this.controls.enableDamping = true;
        this.controls.dampingFactor = 0.05;

        // Add lighting
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
        this.scene.add(ambientLight);

        const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8);
        directionalLight.position.set(5, 10, 5);
        directionalLight.castShadow = true;
        this.scene.add(directionalLight);

        // Add grid on XY plane (Z points up)
        this.grid = new THREE.GridHelper(2, 20, 0x888888, 0xcccccc);
        this.grid.rotation.x = Math.PI / 2;  // Rotate to XY plane
        this.scene.add(this.grid);

        // Add world coordinate frame (X=red, Y=green, Z=blue pointing up)
        this.addCoordinateFrame(this.scene, 0.3, new THREE.Vector3(0, 0, 0));

        // Create arm groups
        this.leftArmGroup = new THREE.Group();
        this.scene.add(this.leftArmGroup);

        this.rightArmGroup = new THREE.Group();
        this.scene.add(this.rightArmGroup);

        // Handle window resize
        window.addEventListener('resize', () => this.onWindowResize());
    }

    animate() {
        requestAnimationFrame(() => this.animate());
        this.controls.update();
        this.renderer.render(this.scene, this.camera);
    }

    onWindowResize() {
        const width = this.container.clientWidth;
        const height = this.container.clientHeight;

        this.camera.aspect = width / height;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(width, height);
    }

    addCoordinateFrame(parent, size = 0.1, position = new THREE.Vector3(0, 0, 0)) {
        const group = new THREE.Group();
        group.position.copy(position);

        // X-axis (red)
        const xGeometry = new THREE.BufferGeometry().setFromPoints([
            new THREE.Vector3(0, 0, 0),
            new THREE.Vector3(size, 0, 0)
        ]);
        const xMaterial = new THREE.LineBasicMaterial({ color: 0xff0000, linewidth: 2 });
        const xAxis = new THREE.Line(xGeometry, xMaterial);
        group.add(xAxis);

        // Add arrow for X
        const xArrow = new THREE.Mesh(
            new THREE.ConeGeometry(size * 0.05, size * 0.15, 8),
            new THREE.MeshBasicMaterial({ color: 0xff0000 })
        );
        xArrow.position.set(size, 0, 0);
        xArrow.rotation.z = -Math.PI / 2;
        group.add(xArrow);

        // Y-axis (green)
        const yGeometry = new THREE.BufferGeometry().setFromPoints([
            new THREE.Vector3(0, 0, 0),
            new THREE.Vector3(0, size, 0)
        ]);
        const yMaterial = new THREE.LineBasicMaterial({ color: 0x00ff00, linewidth: 2 });
        const yAxis = new THREE.Line(yGeometry, yMaterial);
        group.add(yAxis);

        // Add arrow for Y
        const yArrow = new THREE.Mesh(
            new THREE.ConeGeometry(size * 0.05, size * 0.15, 8),
            new THREE.MeshBasicMaterial({ color: 0x00ff00 })
        );
        yArrow.position.set(0, size, 0);
        group.add(yArrow);

        // Z-axis (blue)
        const zGeometry = new THREE.BufferGeometry().setFromPoints([
            new THREE.Vector3(0, 0, 0),
            new THREE.Vector3(0, 0, size)
        ]);
        const zMaterial = new THREE.LineBasicMaterial({ color: 0x0000ff, linewidth: 2 });
        const zAxis = new THREE.Line(zGeometry, zMaterial);
        group.add(zAxis);

        // Add arrow for Z
        const zArrow = new THREE.Mesh(
            new THREE.ConeGeometry(size * 0.05, size * 0.15, 8),
            new THREE.MeshBasicMaterial({ color: 0x0000ff })
        );
        zArrow.position.set(0, 0, size);
        zArrow.rotation.x = Math.PI / 2;
        group.add(zArrow);

        parent.add(group);
        return group;
    }

    updateRobotArm(armName, positions) {
        const armGroup = armName === 'left' ? this.leftArmGroup : this.rightArmGroup;

        // Clear previous visualization
        while (armGroup.children.length > 0) {
            armGroup.remove(armGroup.children[0]);
        }

        if (!positions || positions.length === 0) {
            return;
        }

        // Color based on arm
        const linkColor = armName === 'left' ? 0x3498db : 0xe74c3c;
        const jointColor = armName === 'left' ? 0x2980b9 : 0xc0392b;

        // Draw links and joints
        for (let i = 0; i < positions.length - 1; i++) {
            const start = new THREE.Vector3(...positions[i]);
            const end = new THREE.Vector3(...positions[i + 1]);

            // Draw link as cylinder
            const linkGeometry = new THREE.CylinderGeometry(0.02, 0.02, start.distanceTo(end), 8);
            const linkMaterial = new THREE.MeshPhongMaterial({
                color: linkColor,
                shininess: 30
            });
            const link = new THREE.Mesh(linkGeometry, linkMaterial);

            // Position and orient the link
            link.position.copy(start).lerp(end, 0.5);
            link.lookAt(end);
            link.rotateX(Math.PI / 2);

            armGroup.add(link);

            // Draw joint as sphere
            const jointGeometry = new THREE.SphereGeometry(0.035, 16, 16);
            const jointMaterial = new THREE.MeshPhongMaterial({
                color: jointColor,
                shininess: 60
            });
            const joint = new THREE.Mesh(jointGeometry, jointMaterial);
            joint.position.copy(start);
            armGroup.add(joint);

            // Add coordinate frame at each joint (if enabled)
            if (this.showFrames) {
                this.addCoordinateFrame(armGroup, 0.08, start);
            }
        }

        // Draw end effector
        const eePos = new THREE.Vector3(...positions[positions.length - 1]);
        const eeGeometry = new THREE.SphereGeometry(0.045, 16, 16);
        const eeMaterial = new THREE.MeshPhongMaterial({
            color: 0xf39c12,
            shininess: 80
        });
        const endEffector = new THREE.Mesh(eeGeometry, eeMaterial);
        endEffector.position.copy(eePos);
        armGroup.add(endEffector);

        // Add coordinate frame at end effector
        if (this.showFrames) {
            this.addCoordinateFrame(armGroup, 0.1, eePos);
        }
    }

    resetCamera() {
        this.camera.position.set(2, 2, 2);
        this.camera.up.set(0, 0, 1);  // Ensure Z is up
        this.camera.lookAt(0, 0, 0);
        this.controls.update();
    }

    toggleGrid() {
        this.grid.visible = !this.grid.visible;
    }

    toggleFrames(show) {
        this.showFrames = show;
    }

    setArmBasePosition(armName, position) {
        const armGroup = armName === 'left' ? this.leftArmGroup : this.rightArmGroup;
        armGroup.position.set(position[0], position[1], position[2]);
    }
}

// Export for use in app.js
window.RobotVisualizer = RobotVisualizer;
