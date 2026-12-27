enum Andx_EUnimogFlag
{
	None,
	Blue,
	Green
}

[ComponentEditorProps(category: "Andx/Unimog", description: "Convoy flag on the driver's side: blue, or green on the last vehicle")]
class Andx_UnimogFlagComponentClass : ScriptComponentClass
{
}

//! Only the colour is replicated. Pole and cloth are local entities that exist while the flag is up.
class Andx_UnimogFlagComponent : ScriptComponent
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.ComboBox, desc: "Flag at the start", enumType: Andx_EUnimogFlag), RplProp(onRplName: "OnFlagChanged")]
	protected Andx_EUnimogFlag m_eFlag;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Pole with its holder", params: "et")]
	protected ResourceName m_sPole;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Blue cloth", params: "et")]
	protected ResourceName m_sBlue;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Green cloth, last vehicle", params: "et")]
	protected ResourceName m_sGreen;

	[Attribute("0 0 0", UIWidgets.Coords, desc: "Foot of the pole on the ground, counted from the vehicle")]
	protected vector m_vPole;

	[Attribute("0 0 0", UIWidgets.Coords, desc: "Upper corner of the cloth at the pole, counted from the vehicle")]
	protected vector m_vCloth;

	[Attribute("1", UIWidgets.EditBox, desc: "Size of the cloth, 1 is two metres long")]
	protected float m_fScale;

	protected static const int INTERVAL = 500;

	protected IEntity m_Pole;
	protected IEntity m_Cloth;

	//------------------------------------------------------------------------------------------------
	Andx_EUnimogFlag GetFlag()
	{
		return m_eFlag;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: changes the flag for everybody
	void SetFlag(Andx_EUnimogFlag flag)
	{
		if (flag == m_eFlag)
			return;

		m_eFlag = flag;
		Replication.BumpMe();
		OnFlagChanged();
	}

	//------------------------------------------------------------------------------------------------
	protected void OnFlagChanged()
	{
		if (System.IsConsoleApp()) // nobody looks at it on a server
			return;

		TakeDown();
		GetGame().GetCallqueue().Remove(Check);
		if (m_eFlag == Andx_EUnimogFlag.None)
			return;

		GetGame().GetCallqueue().CallLater(Check, INTERVAL, true);
		Check();
	}

	//------------------------------------------------------------------------------------------------
	//! The flag burns with the vehicle and returns when it is repaired
	protected void Check()
	{
		bool wanted = !Andx_UnimogMarkingsComponent.IsWreck(GetOwner());
		if (wanted == (m_Cloth != null))
			return;

		if (wanted)
			PutUp();
		else
			TakeDown();
	}

	//------------------------------------------------------------------------------------------------
	protected void PutUp()
	{
		TakeDown();
		ResourceName cloth = m_sBlue;
		if (m_eFlag == Andx_EUnimogFlag.Green)
			cloth = m_sGreen;

		m_Pole = Attach(m_sPole, m_vPole, 1);
		m_Cloth = Attach(cloth, m_vCloth, m_fScale);
	}

	//------------------------------------------------------------------------------------------------
	protected IEntity Attach(ResourceName prefab, vector position, float scale)
	{
		Resource resource = Resource.Load(prefab);
		if (!resource || !resource.IsValid())
			return null;

		IEntity owner = GetOwner();
		IEntity entity = GetGame().SpawnEntityPrefabLocal(resource, owner.GetWorld());
		if (!entity)
			return null;

		vector place[4];
		Math3D.MatrixIdentity4(place);
		place[3] = position;
		entity.SetTransform(place);
		entity.SetScale(scale);
		owner.AddChild(entity, -1, EAddChildFlags.AUTO_TRANSFORM);
		return entity;
	}

	//------------------------------------------------------------------------------------------------
	protected void TakeDown()
	{
		SCR_EntityHelper.DeleteEntityAndChildren(m_Cloth);
		SCR_EntityHelper.DeleteEntityAndChildren(m_Pole);
		m_Cloth = null;
		m_Pole = null;
	}

	//------------------------------------------------------------------------------------------------
	//! For players who join later
	override bool RplSave(ScriptBitWriter writer)
	{
		writer.WriteInt(m_eFlag);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override bool RplLoad(ScriptBitReader reader)
	{
		int flag;
		if (!reader.ReadInt(flag))
			return false;

		if (flag != m_eFlag)
		{
			m_eFlag = flag;
			OnFlagChanged();
		}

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
		if (GetGame().InPlayMode() && m_eFlag != Andx_EUnimogFlag.None)
			OnFlagChanged();
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Check);

		TakeDown();
		super.OnDelete(owner);
	}
}

//! At the left end of the bumper, on foot: one action for each flag that is not up
class Andx_UnimogFlagAction : ScriptedUserAction
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.ComboBox, desc: "Flag after the action", enumType: Andx_EUnimogFlag)]
	protected Andx_EUnimogFlag m_eFlag;

	protected Andx_UnimogFlagComponent m_Component;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Component = Andx_UnimogFlagComponent.Cast(pOwnerEntity.FindComponent(Andx_UnimogFlagComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!m_Component || !character || character.IsInVehicle() || Andx_UnimogMarkingsComponent.IsWreck(GetOwner()))
			return false;

		return m_Component.GetFlag() != m_eFlag;
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (Andx_UnimogMarkingsComponent.IsStanding(GetOwner()))
			return true;

		SetCannotPerformReason("The vehicle must stand still");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! Checks again: two players may have started at the same time
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer() && CanBeShownScript(pUserEntity) && CanBePerformedScript(pUserEntity))
			m_Component.SetFlag(m_eFlag);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_eFlag == Andx_EUnimogFlag.Blue)
			outName = "Put up blue flag (convoy)";
		else if (m_eFlag == Andx_EUnimogFlag.Green)
			outName = "Put up green flag (last vehicle)";
		else
			outName = "Take convoy flag down";

		return true;
	}
}
