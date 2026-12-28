[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Canvas of the flatbed: put up and taken down, sides and rear flap rolled up or down, olive or camouflaged cloth")]
class Andx_UnimogCanvasComponentClass : ScriptComponentClass
{
}

//! Roof, sides and flap hang in slots of their own. They are entities without replication, so every computer sets them up from the
//! values here. None of them has colliders: a part that is not there is an entity without a model.
//! The sides are tied to the side boards. A board opens only while its side is rolled up or the canvas is down.
class Andx_UnimogCanvasComponent : ScriptComponent
{
	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Canvas is up at the start"), RplProp(onRplName: "Apply")]
	protected bool m_bFitted;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Camouflaged cloth instead of plain olive"), RplProp(onRplName: "Apply")]
	protected bool m_bCamouflage;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Left side rolled up at the start"), RplProp(onRplName: "Apply")]
	protected bool m_bLeftUp;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Right side rolled up at the start"), RplProp(onRplName: "Apply")]
	protected bool m_bRightUp;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Rear flap closed at the start"), RplProp(onRplName: "Apply")]
	protected bool m_bFlapClosed;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Material of the camouflaged cloth", params: "emat", category: "Models")]
	protected ResourceName m_sCamouflage;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Roof and front wall", params: "xob", category: "Models")]
	protected ResourceName m_sRoof;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Left side hanging down", params: "xob", category: "Models")]
	protected ResourceName m_sLeftDown;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Left side rolled up", params: "xob", category: "Models")]
	protected ResourceName m_sLeftUp;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Right side hanging down", params: "xob", category: "Models")]
	protected ResourceName m_sRightDown;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Right side rolled up", params: "xob", category: "Models")]
	protected ResourceName m_sRightUp;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Rear flap hanging down", params: "xob", category: "Models")]
	protected ResourceName m_sFlapDown;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Rear flap rolled up", params: "xob", category: "Models")]
	protected ResourceName m_sFlapUp;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Strap across the rear, unhooked while the flap hangs down. Empty: this bed has none", params: "xob", category: "Models")]
	protected ResourceName m_sStrap;

	static const int LEFT = 0;
	static const int RIGHT = 1;

	protected static const int RETRY = 200;
	protected static const int MAX_RETRIES = 50;
	protected static const ref array<string> SLOTS = {"Canvas", "Canvas_Side_L", "Canvas_Side_R", "Canvas_Flap", "Flatbed_Strap"};
	protected static const ref array<string> BOARDS = {"Unimog_Flatbed_Board_L", "Unimog_Flatbed_Board_R"}; // signals

	protected int m_iRetries;

	//------------------------------------------------------------------------------------------------
	static Andx_UnimogCanvasComponent Get(IEntity part)
	{
		if (!part)
			return null;

		return Andx_UnimogCanvasComponent.Cast(part.GetRootParent().FindComponent(Andx_UnimogCanvasComponent));
	}

	//------------------------------------------------------------------------------------------------
	bool IsFitted()
	{
		return m_bFitted;
	}

	//------------------------------------------------------------------------------------------------
	bool IsCamouflaged()
	{
		return m_bCamouflage;
	}

	//------------------------------------------------------------------------------------------------
	bool IsFlapClosed()
	{
		return m_bFlapClosed;
	}

	//------------------------------------------------------------------------------------------------
	//! \param[in] side LEFT or RIGHT
	bool IsSideUp(int side)
	{
		if (side == LEFT)
			return m_bLeftUp;

		return m_bRightUp;
	}

	//------------------------------------------------------------------------------------------------
	//! \return true if the cloth of this side is tied to its board
	bool IsSideTied(int side)
	{
		return m_bFitted && !IsSideUp(side);
	}

	//------------------------------------------------------------------------------------------------
	bool IsBoardOpen(int side)
	{
		return Andx_UnimogSignalsComponent.IsOn(GetOwner(), BOARDS[side]);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: puts the canvas up or takes it down for everybody. The cloth stays rolled up above a board that is open
	void SetFitted(bool fitted)
	{
		if (fitted)
			Set(true, m_bLeftUp || IsBoardOpen(LEFT), m_bRightUp || IsBoardOpen(RIGHT), m_bFlapClosed);
		else
			Set(false, m_bLeftUp, m_bRightUp, m_bFlapClosed);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: rolls one side up or down. It stays up while its board is open
	void SetSideUp(int side, bool up)
	{
		up = up || IsBoardOpen(side);
		if (side == LEFT)
			Set(m_bFitted, up, m_bRightUp, m_bFlapClosed);
		else
			Set(m_bFitted, m_bLeftUp, up, m_bFlapClosed);
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void SetFlapClosed(bool closed)
	{
		Set(m_bFitted, m_bLeftUp, m_bRightUp, closed);
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void SetCamouflaged(bool camouflage)
	{
		if (camouflage == m_bCamouflage)
			return;

		m_bCamouflage = camouflage;
		Replication.BumpMe();
		Apply();
	}

	//------------------------------------------------------------------------------------------------
	//! Server: everything at once, for the Game Master and saved games. Boards below a side that hangs down close
	void Set(bool fitted, bool leftUp, bool rightUp, bool flapClosed)
	{
		if (!Replication.IsServer() || (fitted == m_bFitted && leftUp == m_bLeftUp && rightUp == m_bRightUp && flapClosed == m_bFlapClosed))
			return;

		m_bFitted = fitted;
		m_bLeftUp = leftUp;
		m_bRightUp = rightUp;
		m_bFlapClosed = flapClosed;
		foreach (int side, string board : BOARDS)
		{
			if (IsSideTied(side) && IsBoardOpen(side))
				Andx_UnimogSignalsComponent.Set(GetOwner(), board, 0);
		}

		Replication.BumpMe();
		Apply();
	}

	//------------------------------------------------------------------------------------------------
	//! On every computer that shows a picture
	protected void Apply()
	{
		if (System.IsConsoleApp())
			return;

		GetGame().GetCallqueue().Remove(Apply);
		SlotManagerComponent slots = SlotManagerComponent.Cast(GetOwner().FindComponent(SlotManagerComponent));
		if (!slots)
			return;

		array<IEntity> parts = {};
		foreach (string slotName : SLOTS)
		{
			EntitySlotInfo slot = slots.GetSlotByName(slotName);
			if (slot && slot.GetAttachedEntity())
				parts.Insert(slot.GetAttachedEntity());
		}

		int count = SLOTS.Count();
		if (m_sStrap.IsEmpty())
			count--;

		if (parts.Count() < count) // the slots are filled a little later than the vehicle
		{
			if (GetGame().InPlayMode() && m_iRetries++ < MAX_RETRIES)
				GetGame().GetCallqueue().CallLater(Apply, RETRY);

			return;
		}

		array<ResourceName> models = {m_sRoof, m_sLeftDown, m_sRightDown, m_sFlapUp, m_sStrap};
		if (m_bLeftUp)
			models[1] = m_sLeftUp;
		if (m_bRightUp)
			models[2] = m_sRightUp;
		if (m_bFlapClosed)
			models[3] = m_sFlapDown;

		string remap;
		if (m_bCamouflage)
			remap = string.Format("$remap 'Canvas' '%1';", m_sCamouflage);

		foreach (int i, IEntity part : parts)
		{
			bool there = m_bFitted;
			if (i == SLOTS.Count() - 1)
				there = !m_bFitted || !m_bFlapClosed;

			if (there)
				Show(part, models[i], remap);
			else
				part.SetObject(null, string.Empty);
		}
	}

	//------------------------------------------------------------------------------------------------
	protected void Show(notnull IEntity part, ResourceName model, string remap)
	{
		Resource resource = Resource.Load(model);
		if (resource && resource.IsValid())
			part.SetObject(resource.GetResource().ToVObject(), remap);
	}

	//------------------------------------------------------------------------------------------------
	//! For players who join later
	override bool RplSave(ScriptBitWriter writer)
	{
		writer.WriteBool(m_bFitted);
		writer.WriteBool(m_bCamouflage);
		writer.WriteBool(m_bLeftUp);
		writer.WriteBool(m_bRightUp);
		writer.WriteBool(m_bFlapClosed);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override bool RplLoad(ScriptBitReader reader)
	{
		if (!reader.ReadBool(m_bFitted) || !reader.ReadBool(m_bCamouflage) || !reader.ReadBool(m_bLeftUp) || !reader.ReadBool(m_bRightUp) || !reader.ReadBool(m_bFlapClosed))
			return false;

		Apply();
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		SetEventMask(owner, EntityEvent.INIT);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnInit(IEntity owner)
	{
		Apply();
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Apply);

		super.OnDelete(owner);
	}

#ifdef WORKBENCH
	//------------------------------------------------------------------------------------------------
	override bool _WB_OnKeyChanged(IEntity owner, BaseContainer src, string key, BaseContainerList ownerContainers, IEntity parent)
	{
		Apply();
		return false;
	}
#endif
}

//! At the rear, from outside: puts the canvas up or takes it down
class Andx_UnimogCanvasFitAction : ScriptedUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		return character && !character.IsInVehicle() && Andx_UnimogCanvasComponent.Get(GetOwner()) && !Andx_UnimogPartComponent.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (Andx_UnimogMarkingsComponent.IsStanding(GetOwner().GetRootParent()))
			return true;

		SetCannotPerformReason("The vehicle must stand still");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! Checks again: the vehicle may have moved off meanwhile
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer() || !CanBeShownScript(pUserEntity) || !CanBePerformedScript(pUserEntity))
			return;

		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(pOwnerEntity);
		canvas.SetFitted(!canvas.IsFitted());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(GetOwner());
		outName = "Put up canvas";
		if (canvas && canvas.IsFitted())
			outName = "Take down canvas";

		return true;
	}
}

//! Below the rear end of the roof, from outside and from the seats
class Andx_UnimogCanvasFlapAction : ScriptedUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(GetOwner());
		return canvas && canvas.IsFitted() && ChimeraCharacter.Cast(user) && !Andx_UnimogPartComponent.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer() || !CanBeShownScript(pUserEntity))
			return;

		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(pOwnerEntity);
		canvas.SetFlapClosed(!canvas.IsFlapClosed());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(GetOwner());
		outName = "Close canvas flap";
		if (canvas && canvas.IsFlapClosed())
			outName = "Roll up canvas flap";

		return true;
	}
}

//! At one side of the canvas, from outside and from the seats
class Andx_UnimogCanvasSideAction : ScriptedUserAction
{
	[Attribute("0", UIWidgets.ComboBox, "Side", enums: { ParamEnum("Left", "0"), ParamEnum("Right", "1") })]
	protected int m_iSide;

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(GetOwner());
		return canvas && canvas.IsFitted() && ChimeraCharacter.Cast(user) && !Andx_UnimogPartComponent.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(GetOwner());
		if (!canvas.IsSideUp(m_iSide) || !canvas.IsBoardOpen(m_iSide))
			return true;

		SetCannotPerformReason("Close the side board first");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer() || !CanBeShownScript(pUserEntity) || !CanBePerformedScript(pUserEntity))
			return;

		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(pOwnerEntity);
		canvas.SetSideUp(m_iSide, !canvas.IsSideUp(m_iSide));
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(GetOwner());
		outName = "Roll up side";
		if (canvas && canvas.IsSideUp(m_iSide))
			outName = "Roll down side";

		return true;
	}
}

//! Side board: the cloth above it is tied to it
class Andx_UnimogBoardAction : Andx_UnimogSignalAction
{
	[Attribute("0", UIWidgets.ComboBox, "Side", enums: { ParamEnum("Left", "0"), ParamEnum("Right", "1") })]
	protected int m_iSide;

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(GetOwner());
		if (IsOpen() || !canvas || !canvas.IsSideTied(m_iSide))
			return true;

		SetCannotPerformReason("Roll up the side first");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! Checks again: the cloth may have come down meanwhile
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (CanBePerformedScript(pUserEntity))
			super.PerformAction(pOwnerEntity, pUserEntity);
	}
}
