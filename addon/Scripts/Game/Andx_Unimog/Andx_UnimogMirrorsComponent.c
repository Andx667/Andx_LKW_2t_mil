//! One mirror with its live picture
[BaseContainerProps()]
class Andx_UnimogMirror
{
	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Pane that shows the picture, centred on the glass", params: "et")]
	protected ResourceName m_sPane;

	[Attribute("", UIWidgets.EditBox, desc: "Bone the mirror moves with. Empty: the vehicle itself")]
	protected string m_sBone;

	[Attribute("0 0 0", UIWidgets.Coords, desc: "Centre of the glass, counted from the bone")]
	protected vector m_vPosition;

	[Attribute("0 0 -1", UIWidgets.Coords, desc: "Direction the glass faces")]
	protected vector m_vFace;

	[Attribute("180 0 0", UIWidgets.Coords, desc: "Direction of the picture: yaw, pitch, roll. 180 is straight back")]
	protected vector m_vAim;

	[Attribute("40", UIWidgets.EditBox, desc: "Vertical field of view in degrees. More than flat glass would show, as these mirrors are curved")]
	protected float m_fFov;

	[Attribute("256 512 0", UIWidgets.Coords, desc: "Width and height of the picture in pixels, same shape as the glass")]
	protected vector m_vPixels;

	[Attribute("3", UIWidgets.EditBox, desc: "Distance in metres from which it is worth its cost")]
	protected float m_fDistance;

	[Attribute("30", UIWidgets.EditBox, desc: "Pictures per second, 0: no limit. Costs the most")]
	protected int m_iFps;

	[Attribute("600", UIWidgets.EditBox, desc: "Range of view in metres")]
	protected float m_fView;

	protected static const float SEEN = 0.45; // cosine of 63 degrees: wider than the picture on the screen, so that a mirror is ready when it comes into view

	protected Widget m_wRoot;
	protected RTTextureWidget m_wTexture;
	protected ScriptCamera m_Camera;
	protected IEntity m_Pane;

	//------------------------------------------------------------------------------------------------
	bool IsOn()
	{
		return m_wRoot != null;
	}

	//------------------------------------------------------------------------------------------------
	//! \return true if the camera of the player sees the front of the glass
	bool IsSeen(IEntity owner)
	{
		vector mount[4];
		GetMount(owner, mount);
		vector glass = owner.CoordToParent(m_vPosition.Multiply4(mount));
		vector face = owner.VectorToParent(m_vFace.Multiply3(mount));

		vector camera[4];
		BaseWorld world = owner.GetWorld();
		world.GetCurrentCamera(camera);
		vector way = glass - camera[3];
		if (way.Length() > m_fDistance || vector.Dot(way, face) > 0)
			return false;

		return vector.Dot(way.Normalized(), camera[2]) > SEEN;
	}

	//------------------------------------------------------------------------------------------------
	//! Place of the bone in the vehicle
	protected int GetMount(IEntity owner, out vector mount[4])
	{
		Math3D.MatrixIdentity4(mount);
		if (m_sBone.IsEmpty())
			return -1;

		int bone = owner.GetAnimation().GetBoneIndex(m_sBone);
		if (bone != -1) // ids are hashes and may be negative
			owner.GetAnimation().GetBoneMatrix(bone, mount);

		return bone;
	}

	//------------------------------------------------------------------------------------------------
	void SwitchOn(IEntity owner, ResourceName layout, ResourceName exposure, int index)
	{
		m_wRoot = GetGame().GetWorkspace().CreateWidgets(layout);
		if (!m_wRoot)
			return;

		BaseWorld world = owner.GetWorld();
		m_wTexture = RTTextureWidget.Cast(m_wRoot.FindAnyWidget("RTTexture0"));
		RenderTargetWidget target = RenderTargetWidget.Cast(m_wRoot.FindAnyWidget("RenderTarget0"));
		m_Pane = GetGame().SpawnEntityPrefabLocal(Resource.Load(m_sPane), world);
		m_Camera = ScriptCamera.Cast(GetGame().SpawnEntity(ScriptCamera, world));
		if (!m_wTexture || !target || !m_Pane || !m_Camera)
		{
			SwitchOff();
			return;
		}

		vector mount[4], place[4];
		Math3D.MatrixIdentity4(place);
		place[3] = m_vPosition;
		m_Pane.SetTransform(place);
		owner.AddChild(m_Pane, GetMount(owner, mount), EAddChildFlags.AUTO_TRANSFORM);

		Math3D.AnglesToMatrix(m_vAim, place);
		place[3] = m_vFace * 0.02;
		m_Camera.SetTransform(place);
		m_Camera.Index = index;
		m_Camera.FreeFly = false;
		world.SetCameraVerticalFOV(index, m_fFov);
		world.SetCameraNearPlane(index, 0.05);
		world.SetCameraFarPlane(index, m_fView);
		m_Pane.AddChild(m_Camera, -1, EAddChildFlags.AUTO_TRANSFORM);

		// the picture has the shape of the glass, so that no part of it is drawn in vain
		FrameSlot.SetSize(m_wTexture, m_vPixels[0], m_vPixels[1]);
		target.SetWorld(world, index);
		target.SetResolutionScale(1, 1);
		target.SetMaxFPS(m_iFps);
		m_wTexture.SetRenderTarget(m_Pane);

		// always set: a sight may have left its effect on this camera
		world.SetCameraPostProcessEffect(index, 11, PostProcessEffectType.ThermalImaging, "");
		world.SetCameraPostProcessEffect(index, SCR_NV2DSightsComponentClass.HDR_PRIORITY, PostProcessEffectType.HDR, exposure);
	}

	//------------------------------------------------------------------------------------------------
	void SwitchOff()
	{
		if (m_wTexture && m_Pane)
			m_wTexture.RemoveRenderTarget(m_Pane);

		if (m_Camera && !m_Camera.IsDeleted())
			delete m_Camera;

		if (m_Pane && !m_Pane.IsDeleted())
			delete m_Pane;

		if (m_wRoot)
			m_wRoot.RemoveFromHierarchy();

		m_wTexture = null;
		m_wRoot = null;
	}
}

[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Live pictures in the mirrors")]
class Andx_UnimogMirrorsComponentClass : ScriptComponentClass
{
}

//! Shows in each mirror what is behind the vehicle.
//! Every mirror draws the world once more, so one only runs for a player who sits in this vehicle and has its glass in view, with a limited number of pictures per second.
//! Everybody else sees the plain glass of the model.
class Andx_UnimogMirrorsComponent : ScriptComponent
{
	[Attribute(defvalue: "{EF091399D840192D}UI/layouts/Sights/PictureInPictureSightsLayout.layout", uiwidget: UIWidgets.ResourceNamePicker, desc: "Layout with the widgets RTTexture0 and RenderTarget0", params: "layout")]
	protected ResourceName m_sLayout;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Exposure of the picture. It must leave the light as it is, because the player's own view exposes it once more", params: "emat")]
	protected ResourceName m_sExposure;

	[Attribute("", UIWidgets.Object, desc: "Mirrors")]
	protected ref array<ref Andx_UnimogMirror> m_aMirrors;

	protected static const int CAMERA = 11; // first one. The game's sights use 8, the screens of the Fennek 9 and 10
	protected static const int INTERVAL = 100;

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode() && RplSession.Mode() != RplMode.Dedicated)
			GetGame().GetCallqueue().CallLater(Check, INTERVAL, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	//! \return number of mirrors that show a picture now
	int CountOn()
	{
		int count;
		foreach (Andx_UnimogMirror mirror : m_aMirrors)
		{
			if (mirror.IsOn())
				count++;
		}
		return count;
	}

	//------------------------------------------------------------------------------------------------
	//! Only seats of the vehicle itself: benches and guns are entities of their own
	protected bool IsInside(IEntity owner)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(SCR_PlayerController.GetLocalControlledEntity());
		if (!character || !character.IsInVehicle())
			return false;

		BaseCompartmentSlot seat = character.GetCompartmentAccessComponent().GetCompartment();
		return seat && seat.GetOwner() == owner && !Andx_UnimogPartComponent.IsWreck(owner);
	}

	//------------------------------------------------------------------------------------------------
	protected void Check(IEntity owner)
	{
		if (!owner)
			return;

		bool inside = IsInside(owner);
		foreach (int i, Andx_UnimogMirror mirror : m_aMirrors)
		{
			bool wanted = inside && mirror.IsSeen(owner);
			if (wanted && !mirror.IsOn())
				mirror.SwitchOn(owner, m_sLayout, m_sExposure, CAMERA + i);
			else if (!wanted && mirror.IsOn())
				mirror.SwitchOff();
		}
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Check);

		foreach (Andx_UnimogMirror mirror : m_aMirrors)
			mirror.SwitchOff();

		super.OnDelete(owner);
	}
}
