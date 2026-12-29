//! Saved games: emblem and tape on the number plates
class Andx_UnimogMarkingsComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_UnimogMarkingsComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		Andx_UnimogMarkingsComponent markings = Andx_UnimogMarkingsComponent.Cast(component);
		bool taped = markings.IsPlateTaped();
		int emblem = markings.GetEmblem();
		context.WriteValue("version", 1);
		context.WriteValue("plateTaped", taped);
		context.WriteValue("emblem", emblem);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		Andx_UnimogMarkingsComponent markings = Andx_UnimogMarkingsComponent.Cast(component);
		int version;
		context.ReadValue("version", version);
		bool taped;
		if (context.ReadValue("plateTaped", taped))
			markings.SetPlateTaped(taped);

		int emblem;
		if (context.ReadValue("emblem", emblem))
			markings.SetEmblem(emblem);

		return true;
	}
}

//! Saved games: how far the ambulance heals
class Andx_UnimogAmbulanceComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_UnimogAmbulanceComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		int healing = Andx_UnimogAmbulanceComponent.Cast(component).GetHealing();
		context.WriteValue("version", 1);
		context.WriteValue("healing", healing);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		int healing;
		if (context.ReadValue("healing", healing))
			Andx_UnimogAmbulanceComponent.Cast(component).SetHealing(healing);

		return true;
	}
}

//! Saved games: canvas of the flatbed. The boards are not saved, they start closed
class Andx_UnimogCanvasComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_UnimogCanvasComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Cast(component);
		bool fitted = canvas.IsFitted();
		bool camouflage = canvas.IsCamouflaged();
		bool leftUp = canvas.IsSideUp(Andx_UnimogCanvasComponent.LEFT);
		bool rightUp = canvas.IsSideUp(Andx_UnimogCanvasComponent.RIGHT);
		bool flapClosed = canvas.IsFlapClosed();
		context.WriteValue("version", 1);
		context.WriteValue("fitted", fitted);
		context.WriteValue("camouflage", camouflage);
		context.WriteValue("leftUp", leftUp);
		context.WriteValue("rightUp", rightUp);
		context.WriteValue("flapClosed", flapClosed);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Cast(component);
		int version;
		context.ReadValue("version", version);
		// in the order in which they were written, otherwise nothing is found
		bool fitted;
		bool camouflage;
		bool leftUp;
		bool rightUp;
		bool flapClosed;
		if (context.ReadValue("fitted", fitted) && context.ReadValue("camouflage", camouflage) && context.ReadValue("leftUp", leftUp) && context.ReadValue("rightUp", rightUp) && context.ReadValue("flapClosed", flapClosed))
		{
			canvas.SetCamouflaged(camouflage);
			canvas.Set(fitted, leftUp, rightUp, flapClosed);
		}

		return true;
	}
}

//! Saved games: which sides of the box have a bench
class Andx_UnimogSeatingComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_UnimogSeatingComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		int seated = Andx_UnimogSeatingComponent.Cast(component).GetSeated();
		context.WriteValue("version", 1);
		context.WriteValue("seated", seated);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		int seated;
		if (context.ReadValue("seated", seated))
			Andx_UnimogSeatingComponent.Cast(component).SetSeated(seated);

		return true;
	}
}

//! Saved games: convoy flag
class Andx_UnimogFlagComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_UnimogFlagComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		int flag = Andx_UnimogFlagComponent.Cast(component).GetFlag();
		context.WriteValue("version", 1);
		context.WriteValue("flag", flag);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		int flag;
		if (context.ReadValue("flag", flag))
			Andx_UnimogFlagComponent.Cast(component).SetFlag(flag);

		return true;
	}
}

//! Saved games: command post set up, its door
class Andx_UnimogCommandPostComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_UnimogCommandPostComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		Andx_UnimogCommandPostComponent post = Andx_UnimogCommandPostComponent.Cast(component);
		bool setUp = post.IsSetUp();
		bool doorOpen = post.IsDoorOpen();
		context.WriteValue("version", 1);
		context.WriteValue("setUp", setUp);
		context.WriteValue("doorOpen", doorOpen);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		bool setUp;
		bool doorOpen;
		if (context.ReadValue("setUp", setUp) && context.ReadValue("doorOpen", doorOpen))
			Andx_UnimogCommandPostComponent.Cast(component).Set(setUp, doorOpen);

		return true;
	}
}

//! Saved games: workshop set up
class Andx_UnimogWorkshopComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_UnimogWorkshopComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		bool setUp = Andx_UnimogWorkshopComponent.Cast(component).IsSetUp();
		context.WriteValue("version", 1);
		context.WriteValue("setUp", setUp);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		bool setUp;
		if (context.ReadValue("setUp", setUp))
			Andx_UnimogWorkshopComponent.Cast(component).SetUp(setUp);

		return true;
	}
}

//! Saved games: covers on windows and headlamps
class Andx_UnimogWindowCoversComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_UnimogWindowCoversComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		bool fitted = Andx_UnimogWindowCoversComponent.Cast(component).IsFitted();
		context.WriteValue("version", 1);
		context.WriteValue("fitted", fitted);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		bool fitted;
		if (context.ReadValue("fitted", fitted))
			Andx_UnimogWindowCoversComponent.Cast(component).SetFitted(fitted);

		return true;
	}
}
